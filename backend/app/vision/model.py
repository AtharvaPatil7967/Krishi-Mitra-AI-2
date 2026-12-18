import numpy as np

def color_features(image):
    a=np.asarray(image.resize((64,64)),dtype=float)/255
    return np.concatenate([np.histogram(a[:,:,i],bins=16,range=(0,1),density=True)[0] for i in range(3)]+[a.mean(axis=(0,1)),a.std(axis=(0,1))]).astype('float32')

def backbone(pretrained=False):
    from torchvision.models import mobilenet_v3_small,MobileNet_V3_Small_Weights
    from torch import nn
    model=mobilenet_v3_small(weights=MobileNet_V3_Small_Weights.IMAGENET1K_V1 if pretrained else None)
    model.classifier=nn.Identity();model.eval()
    for parameter in model.parameters():parameter.requires_grad=False
    return model
