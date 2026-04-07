from PIL import Image, ImageDraw, ImageFont
import os

def generate_icon():
    # Make sure assets dir exists
    os.makedirs('assets', exist_ok=True)
    
    size = 256
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    
    # Draw cyan circle
    margin = 10
    d.ellipse([(margin, margin), (size-margin, size-margin)], fill=(6, 182, 212, 255))
    
    # We will draw a simple large N
    # If a font doesn't exist, we fall back to default, however default doesn't scale.
    # So we manually draw an 'N' with polygons
    w = 60
    h = 100
    cx = size // 2
    cy = size // 2
    
    # Manually drawing N in white
    path = [
        (cx - w, cy + h),
        (cx - 20, cy + h),
        (cx + w, cy - h + 20),
        (cx + w, cy + h),
        (cx + w + 40, cy + h),
        (cx + w + 40, cy - h),
        (cx + 20, cy - h),
        (cx - w, cy + h - 20),
        (cx - w, cy - h),
        (cx - w - 40, cy - h),
        (cx - w - 40, cy + h)
    ]
    
    d.polygon(path, fill='white')

    img.save('assets/icon.png')
    img.save('assets/icon.ico', format='ICO', sizes=[(256, 256)])
    print("Generated assets/icon.png and assets/icon.ico successfully!")

if __name__ == '__main__':
    generate_icon()
