import cv2
import os

# Convert AT&T .pgm photos to .jpg format for web display
# Browsers cannot display .pgm files directly
for i in range(1, 41):
    src = f'data/att_faces/s{i}/1.pgm'
    dst = f'src/static/photos/s{i}.jpg'
    
    # Read the .pgm image using OpenCV
    image = cv2.imread(src, cv2.IMREAD_GRAYSCALE)
    
    if image is not None:
        # Save as .jpg which browsers can display
        cv2.imwrite(dst, image)
        print(f'Converted s{i}')
    else:
        print(f'Failed to read s{i}')

print('Done!')