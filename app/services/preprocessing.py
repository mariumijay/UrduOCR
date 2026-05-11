import cv2, numpy as np
from pathlib import Path
import tempfile, os

class PreprocessingService:

    def run(self, image_path: str) -> str:
        '''Full pipeline. Returns path to cleaned image.'''
        img = cv2.imread(image_path)
        img = self.normalize_resolution(img)
        img = self.deskew(img)
        img = self.remove_noise(img)
        img = self.enhance_contrast(img)
        img = self.binarize(img)
        out = self._save_temp(img, image_path)
        return out

    def normalize_resolution(self, img, target_dpi=300):
        h, w = img.shape[:2]
        if max(h,w) < 1000:
            scale = 2.0
            img = cv2.resize(img, None, fx=scale, fy=scale,
                             interpolation=cv2.INTER_CUBIC)
        return img

    def deskew(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray = cv2.bitwise_not(gray)
        coords = np.column_stack(np.where(gray > 0))
        angle  = cv2.minAreaRect(coords)[-1]
        if angle < -45: angle = -(90 + angle)
        else:           angle = -angle
        if abs(angle) < 0.5: return img   # skip tiny angles
        (h, w) = img.shape[:2]
        M = cv2.getRotationMatrix2D((w//2, h//2), angle, 1.0)
        return cv2.warpAffine(img, M, (w,h),
                   flags=cv2.INTER_CUBIC,
                   borderMode=cv2.BORDER_REPLICATE)

    def remove_noise(self, img):
        return cv2.fastNlMeansDenoisingColored(img, None, 10, 10, 7, 21)

    def enhance_contrast(self, img):
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
        l = clahe.apply(l)
        return cv2.cvtColor(cv2.merge([l,a,b]), cv2.COLOR_LAB2BGR)

    def binarize(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        # Adaptive threshold handles uneven lighting
        return cv2.adaptiveThreshold(gray, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2)

    def _save_temp(self, img, original_path: str) -> str:
        p = Path(original_path)
        out = str(p.parent / f'preprocessed_{p.name}')
        cv2.imwrite(out, img)
        return out
