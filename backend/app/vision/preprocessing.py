import io,warnings,hashlib
from functools import lru_cache
from PIL import Image,ImageOps,UnidentifiedImageError
import numpy as np
MAX_BYTES=5*1024*1024
Image.MAX_IMAGE_PIXELS=12_000_000
ALLOWED={'image/jpeg':'JPEG','image/png':'PNG','image/webp':'WEBP'}
class ImageError(ValueError):pass

def decode(data,mime=None):
    if not data or len(data)>MAX_BYTES:raise ImageError('Image must be between 1 byte and 5 MiB.')
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error',Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data)) as image:
                if image.format not in ALLOWED.values():raise ImageError('Only decoded JPEG, PNG and WebP images are accepted.')
                if mime is not None and (mime not in ALLOWED or ALLOWED[mime]!=image.format):raise ImageError('MIME type does not match decoded content.')
                if max(image.size)>4096 or min(image.size)<32 or image.width*image.height>12_000_000:raise ImageError('Dimensions must be 32â€“4096 pixels and at most 12 megapixels.')
                if getattr(image,'n_frames',1)!=1:raise ImageError('Animated images are unsupported.')
                image.verify()
            with Image.open(io.BytesIO(data)) as image:return ImageOps.exif_transpose(image).convert('RGB').copy()
    except (UnidentifiedImageError,OSError,ValueError,SyntaxError,OverflowError,Image.DecompressionBombWarning,Image.DecompressionBombError) as error:
        raise ImageError(str(error) if isinstance(error,ImageError) else 'Image is corrupt, unsafe or cannot be decoded.') from None

def hashes(image):
    digest=hashlib.sha256(str(image.size).encode()+image.tobytes()).hexdigest()
    a=np.array(image.convert('L').resize((9,8)));bits=(a[:,1:]>a[:,:-1]).reshape(-1)
    return digest,int(''.join('1' if b else '0' for b in bits),2)

def quality_issue(image):
    """Detect extreme exposure or very little edge detail in a bounded preview."""
    preview = image.convert('L')
    preview.thumbnail((256, 256))
    luminance = np.asarray(preview, dtype=np.float32)
    if np.mean(luminance <= 12) >= .99:
        return 'too_dark', 'The photo is too dark to screen. Retake it in even daylight.'
    if np.mean(luminance >= 243) >= .99:
        return 'too_bright', 'The photo is too bright to screen. Retake it away from glare.'
    if min(luminance.shape) < 3:
        return 'too_little_detail', 'The photo is too narrow to screen. Frame one whole leaf.'
    core = luminance[1:-1, 1:-1]
    laplacian = (luminance[:-2, 1:-1] + luminance[2:, 1:-1]
                 + luminance[1:-1, :-2] + luminance[1:-1, 2:] - 4 * core)
    if float(np.sqrt(np.mean(laplacian ** 2))) < 1.0:
        return 'too_little_detail', 'The photo has too little visible detail. Move closer and focus on one leaf.'
    return None


@lru_cache(maxsize=1)
def inference_transform():
    from torchvision.models import MobileNet_V3_Small_Weights
    return MobileNet_V3_Small_Weights.IMAGENET1K_V1.transforms()


def transform(image):
    return inference_transform()(image)
