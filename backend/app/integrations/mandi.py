"""Bounded OGD diagnostic acquisition. Official persistence is an operator action."""
import http.client
import json
import ssl
import time
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from urllib.parse import quote, quote_plus, urlencode, urlsplit
from zoneinfo import ZoneInfo

from app.core.config import Settings
from app.integrations.http import SourceError

RESOURCE_ID = '9ef84268-d588-465a-a308-a864a43d0070'
CATALOG_ID = '6141ea17-a69d-4713-b600-0a43c8fd9a6c'
URL = 'https://api.data.gov.in/resource/' + RESOURCE_ID
TITLE = 'Current Daily Price of Various Commodities from Various Markets (Mandi)'
CROPS = ('Tomato', 'Potato', 'Onion', 'Cabbage', 'Brinjal')
IDENTITY = ('state', 'district', 'market', 'commodity', 'variety', 'grade')
PRICE_FIELDS = ('min_price', 'modal_price', 'max_price')
IST = ZoneInfo('Asia/Kolkata')
MAX_BODY = 512 * 1024


def _https(params):
    endpoint = urlsplit(URL)
    connection = http.client.HTTPSConnection(endpoint.hostname, timeout=8, context=ssl.create_default_context())
    try:
        connection.connect()
        connection.sock.settimeout(12)
        deadline = time.monotonic() + 15
        connection.request('GET', endpoint.path + '?' + urlencode(params), headers={
            'Accept': 'application/json', 'Accept-Encoding': 'identity',
        })
        with connection.getresponse() as response:
            if response.status != 200:
                return response.status, b''
            raw = bytearray()
            while True:
                chunk = response.read1(65_536)
                if time.monotonic() >= deadline or len(raw) + len(chunk) > MAX_BODY:
                    raise SourceError('MANDI_RESPONSE_BOUND')
                if not chunk:
                    return response.status, bytes(raw)
                raw.extend(chunk)
    finally:
        connection.close()


def _fetch(params, key, transport, sleep):
    for attempt in range(2):
        try:
            status, raw = transport({**params, 'api-key': key})
        except (OSError, http.client.HTTPException):
            if attempt:
                raise SourceError('CONNECTION_FAILED') from None
        else:
            if status == 200:
                if len(raw) > MAX_BODY:
                    raise SourceError('MANDI_RESPONSE_BOUND')
                secrets = {key, quote(key, safe=''), quote_plus(key, safe='')}
                if any(secret.encode() in raw for secret in secrets):
                    raise SourceError('SENSITIVE_MANDI_RESPONSE')
                return raw
            if status in (401, 403):
                raise SourceError('AUTHENTICATION_FAILED')
            if status == 429:
                raise SourceError('RATE_LIMITED')
            if not 500 <= status <= 599:
                raise SourceError('PROVIDER_REQUEST_FAILED')
            if attempt:
                raise SourceError('PROVIDER_UNAVAILABLE')
        sleep(6)


def _number(value):
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, str) and value.isascii() and value.isdecimal() and len(value) <= 10:
        return int(value)
    raise ValueError()


def _envelope(raw, offset, limit):
    try:
        def unique_keys(pairs):
            output = dict(pairs)
            if len(output) != len(pairs):
                raise ValueError()
            return output

        data = json.loads(raw, parse_float=Decimal, object_pairs_hook=unique_keys)
        if (not isinstance(data, dict) or data.get('status') != 'ok'
                or data.get('index_name') != RESOURCE_ID or data.get('catalog_uuid') != CATALOG_ID
                or data.get('title') != TITLE or data.get('source') != 'data.gov.in'
                or not isinstance(data.get('version'), str) or not data['version'].strip()):
            raise ValueError()
        records = data['records']
        total, count = _number(data['total']), _number(data['count'])
        if (not isinstance(records, list) or count != len(records) or count > limit
                or (count and offset + count > total)
                or _number(data['offset']) != offset or _number(data['limit']) != limit):
            raise ValueError()
    except (ValueError, KeyError, TypeError, RecursionError):
        raise SourceError('INVALID_MANDI_RESPONSE') from None
    return data, total


def _normalize(value):
    return value.strip().casefold() if isinstance(value, str) else None


def _present(value):
    return isinstance(value, str) and value.strip().casefold() not in ('', 'na', 'n/a', 'null')


def review_pages(pages):
    """Use source-local labels for identity and normalized text only for filter matching."""
    seen, conflicts = {}, set()
    reviews = []
    for receipt, data in pages:
        rows = []
        for index, raw in enumerate(data['records']):
            commodity = raw.get('commodity') if isinstance(raw, dict) else None
            expected = receipt['parameters']['filters[commodity]']
            row = {'index': index, 'raw_commodity': commodity if isinstance(commodity, str) else None,
                   'normalized_commodity': _normalize(commodity), 'expected_commodity': expected,
                   'status': 'quarantined_observation'}
            rows.append(row)
            if not isinstance(raw, dict):
                row['reason'] = 'malformed_record'
                continue
            if not all(_present(raw.get(field)) for field in IDENTITY):
                row['reason'] = 'missing_exact_identity'
                continue
            for name in IDENTITY:
                param = 'filters[' + ('state.keyword' if name == 'state' else name) + ']'
                if param in receipt['parameters'] and _normalize(raw[name]) != _normalize(receipt['parameters'][param]):
                    row['reason'] = 'non_exact_commodity' if name == 'commodity' else 'source_filter_mismatch'
                    break
            if 'reason' in row:
                continue
            try:
                observed = datetime.strptime(raw['arrival_date'], '%d/%m/%Y').date()
                if observed > datetime.fromisoformat(receipt['retrieved_at']).astimezone(IST).date():
                    raise ValueError()
                prices = [Decimal(str(raw[key])) for key in PRICE_FIELDS]
                if (any(not p.is_finite() or not 0 < p <= 1_000_000 or p.as_tuple().exponent < -4 for p in prices)
                        or prices != sorted(prices)):
                    raise ValueError()
            except (KeyError, ValueError, TypeError, InvalidOperation):
                row['reason'] = 'invalid_date_or_prices'
                continue
            series = {field: raw[field] for field in IDENTITY}
            identity = (*series.values(), observed.isoformat())
            row.update(series=series, observed_on=observed.isoformat(), prices=[str(p) for p in prices],
                       retrieved_at=receipt['retrieved_at'], receipt_sha256=receipt['sha256'])
            if identity in conflicts:
                row['reason'] = 'conflicting_prices'
            elif identity not in seen:
                row.update(status='diagnostic_observation', reason='exact_valid')
                seen[identity] = (prices, [row])
            elif seen[identity][0] == prices:
                row.update(status='duplicate', reason='identical_observation')
                seen[identity][1].append(row)
            else:
                for previous in seen.pop(identity)[1]:
                    previous.update(status='quarantined_observation', reason='conflicting_prices')
                conflicts.add(identity)
                row['reason'] = 'conflicting_prices'
        reviews.append(rows)
    return reviews


def verify_receipt(receipt, raw, policy_version):
    if (receipt.get('resource_id') != RESOURCE_ID or receipt.get('catalog_id') != CATALOG_ID
            or receipt.get('http_status') != 200 or receipt.get('envelope_status') != 'ok'
            or receipt.get('source_policy_version') != policy_version
            or len(raw) > MAX_BODY or len(raw) != receipt.get('byte_length')
            or sha256(raw).hexdigest() != receipt.get('sha256')):
        raise ValueError('Receipt bytes or policy do not match')
    params = receipt['parameters']
    validate_parameters(params)
    fetched = datetime.fromisoformat(receipt['retrieved_at'])
    if fetched.utcoffset() is None:
        raise ValueError('Receipt timestamp requires an offset')
    data, total = _envelope(raw, params['offset'], params['limit'])
    if (data['version'] != receipt.get('provider_version') or len(data['records']) != receipt.get('returned_count')
            or total != receipt.get('reported_total')):
        raise ValueError('Receipt metadata does not match provider envelope')
    return data


def validate_parameters(params):
    allowed = {'format', 'limit', 'offset', *(
        'filters[' + ('state.keyword' if name == 'state' else name) + ']' for name in IDENTITY)}
    if (set(params) - allowed or params.get('format') != 'json'
            or type(params.get('limit')) is not int or not 1 <= params['limit'] <= 100
            or type(params.get('offset')) is not int or not 0 <= params['offset'] <= 10_000
            or params.get('filters[commodity]') not in CROPS or not _present(params.get('filters[state.keyword]'))
            or any(not _present(v) or len(v) > 120 or any(ord(ch) < 32 for ch in v)
                   for k,v in params.items() if k.startswith('filters['))):
        raise ValueError('Invalid bounded mandi parameters')


def acquire(commodity, market=None, pages=1, page_size=100, unit=None, dry_run=False, *,
            state='Maharashtra', district=None, variety=None, grade=None, offset=0,
            transport=_https, sleep=time.sleep, receipt_sink=None, policy_version='pending-v1',
            allow_incomplete=False):
    key = Settings().data_gov_api_key
    if not key or not key.strip():
        raise SourceError('API_KEY_REQUIRED')
    if not dry_run:
        raise SourceError('OFFICIAL_PERSISTENCE_NOT_APPROVED')
    if unit not in (None, 'INR_PER_QUINTAL', 'INR_PER_KG'):
        raise SourceError('VERIFIED_SOURCE_UNIT_REQUIRED')
    if type(pages) is not int or not 1 <= pages <= 10:
        raise ValueError('Use 1 to 10 pages')
    filters = {'state.keyword':state, 'district':district, 'market':market,
               'commodity':commodity, 'variety':variety, 'grade':grade}
    parameters = {'format':'json','limit':page_size,'offset':offset, **{
        f'filters[{name}]':value for name,value in filters.items() if value is not None}}
    validate_parameters(parameters)
    if not isinstance(policy_version, str) or not policy_version or len(policy_version) > 80:
        raise ValueError('Invalid source policy version')
    if any(secret in str(v) for secret in {key, quote(key, safe=''), quote_plus(key, safe='')}
           for v in (*parameters.values(), policy_version)):
        raise SourceError('SENSITIVE_MANDI_REQUEST')
    pages_found, saved_bodies, fingerprints = [], [], set()
    failure = None
    complete = False
    for index in range(pages):
        params = {**parameters, 'offset':offset + index * page_size}
        validate_parameters(params)
        if index:
            sleep(6)
        try:
            raw = _fetch(params, key, transport, sleep)
            data, total = _envelope(raw, params['offset'], page_size)
            if key in json.dumps(data, ensure_ascii=False, default=str):
                raise SourceError('SENSITIVE_MANDI_RESPONSE')
            fingerprint = sha256(json.dumps(data['records'], sort_keys=True, default=str).encode()).hexdigest()
            if data['records'] and fingerprint in fingerprints:
                raise SourceError('REPEATED_MANDI_PAGE')
        except SourceError as error:
            if not allow_incomplete:
                raise
            failure = error.code
            break
        fingerprints.add(fingerprint)
        count = len(data['records'])
        receipt = dict(resource_id=RESOURCE_ID,catalog_id=CATALOG_ID,provider_version=data['version'],
            parameters=params,retrieved_at=datetime.now(UTC).isoformat(),http_status=200,envelope_status='ok',
            byte_length=len(raw),sha256=sha256(raw).hexdigest(),returned_count=count,reported_total=total,
            source_policy_version=policy_version)
        pages_found.append((receipt,data))
        saved_bodies.append(raw)
        if len({r['reported_total'] for r,_ in pages_found}) > 1:
            failure = 'INCONSISTENT_PROVIDER_TOTAL'
            break
        if params['offset'] + count >= total:
            complete = offset == 0 and (offset <= total)
            break
        if count < page_size:
            failure = 'INCOMPLETE_PROVIDER_PAGE'
            break
    reviews = review_pages(pages_found)
    accepted, quarantine, duplicates = [], [], 0
    for (receipt,_), raw, rows in zip(pages_found,saved_bodies,reviews):
        good = [r for r in rows if r['status']=='diagnostic_observation']
        rejected = [r for r in rows if r['status']=='quarantined_observation']
        repeated = sum(r['status']=='duplicate' for r in rows)
        receipt.update(accepted_count=len(good),rejected_count=len(rejected),duplicate_count=repeated)
        accepted.extend(good)
        quarantine.extend(rejected)
        duplicates += repeated
        if receipt_sink:
            receipt_sink(receipt,raw)
    dates = sorted(row['observed_on'] for row in accepted)
    return dict(status='diagnostic_only', collection_status='complete' if complete else
                'source_unavailable' if not pages_found else 'incomplete', failure=failure,
                pagination_complete=complete, requested_page_cap=pages,
                raw_count=sum(r['returned_count'] for r,_ in pages_found),
                accepted_count=len(accepted),rejected_count=len(quarantine),duplicates=duplicates,
                quarantine=quarantine, observations=accepted, receipts=[r for r,_ in pages_found],
                earliest_observation=dates[0] if dates else None, latest_observation=dates[-1] if dates else None,
                checked_at=datetime.now(UTC).isoformat(),source=URL)
