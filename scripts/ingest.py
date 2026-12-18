"""Bounded acquisition CLI. No legacy inputs supported."""
import sys,json,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.integrations.mandi import acquire
from app.services.weather import fetch_weather
from app.integrations.http import SourceError
parser=argparse.ArgumentParser()
parser.add_argument('kind',choices=['mandi','weather'])
parser.add_argument('--commodity',default='Tomato');parser.add_argument('--market')
parser.add_argument('--state',default='Maharashtra');parser.add_argument('--district')
parser.add_argument('--variety');parser.add_argument('--grade');parser.add_argument('--offset',type=int,default=0)
parser.add_argument('--pages',type=int,default=1);parser.add_argument('--page-size',type=int,default=100)
parser.add_argument('--unit',choices=['INR_PER_QUINTAL','INR_PER_KG'])
parser.add_argument('--dry-run',action='store_true')
parser.add_argument('--latitude',type=float,default=18.51957);parser.add_argument('--longitude',type=float,default=73.85535)
parser.add_argument('--days',type=int,default=1);parser.add_argument('--start');parser.add_argument('--end')
args=parser.parse_args()
try:
 if args.kind=='mandi':
  if args.start or args.end:raise SourceError('HISTORICAL_FILTER_NOT_VERIFIED')
  result=acquire(args.commodity,args.market,args.pages,args.page_size,args.unit,args.dry_run,
                 state=args.state,district=args.district,variety=args.variety,grade=args.grade,offset=args.offset)
 else:
  if not -90<=args.latitude<=90 or not -180<=args.longitude<=180 or not 1<=args.days<=7:raise ValueError('Invalid location/days')
  if bool(args.start)!=bool(args.end):raise ValueError('Provide both start and end dates')
  result=fetch_weather(args.latitude,args.longitude,args.days,args.start,args.end,persist=not args.dry_run)
  if args.dry_run:result={'validated_points':len(result[1]),'dry_run':True}
  else:result=result.model_dump(mode='json')
 print(json.dumps(result,indent=2))
except SourceError as exc:
 print(json.dumps({'status':'unavailable','code':exc.code}));sys.exit(1)
