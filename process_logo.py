#!/usr/bin/env python3
"""
AxonForge Logo Processor
- Removes background from logo
- Enhances image quality (upscale)
"""

import os
import sys
from PIL import Image, ImageEnhance, ImageFilter
import numpy as np

# Try to import optional enhancement libraries
try:
    import cv2

    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False
    print("OpenCV not available, using basic enhancement")


def remove_background(input_path, output_path):
    """Remove background using rembg"""
    try:
        from rembg import remove

        print(f"Removing background from: {input_path}")
        input_img = Image.open(input_path)

        # Remove background
        output_img = remove(input_img)

        # Save with transparency
        output_img.save(output_path)
        print(f"Saved background-removed image to: {output_path}")
        return True
    except Exception as e:
        print(f"Error removing background: {e}")
        return False


def enhance_with_cv2(input_path, output_path, scale=4):
    """Enhance image using OpenCV super resolution (if available)"""
    if not HAS_CV2:
        return enhance_basic(input_path, output_path)

    try:
        print(f"Enhancing image with OpenCV (4x upscale)...")

        # Read image
        img = cv2.imread(input_path, cv2.IMREAD_UNCHANGED)

        # Check if image has alpha channel (transparency)
        has_alpha = img.shape[2] == 4 if len(img.shape) == 3 else False

        if has_alpha:
            # Split channels
            bgr = img[:, :, :3]
            alpha = img[:, :, 3]

            # Convert BGR to RGB
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)

            # Upscale using Lanczos (better quality than resize)
            h, w = rgb.shape[:2]
            upscaled = cv2.resize(
                rgb, (w * scale, h * scale), interpolation=cv2.INTER_LANCZOS4
            )

            # Also upscale alpha
            alpha_upscaled = cv2.resize(
                alpha, (w * scale, h * scale), interpolation=cv2.INTER_LANCZOS4
            )

            # Convert back to RGBA
            rgb_upscaled = cv2.cvtColor(upscaled, cv2.COLOR_RGB2BGR)
            output = cv2.merge([rgb_upscaled, alpha_upscaled])
        else:
            # Regular image
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            h, w = rgb.shape[:2]
            output = cv2.resize(
                rgb, (w * scale, h * scale), interpolation=cv2.INTER_LANCZOS4
            )
            output = cv2.cvtColor(output, cv2.COLOR_RGB2BGR)

        # Save
        cv2.imwrite(output_path, output)
        print(f"Saved enhanced image to: {output_path}")
        return True
    except Exception as e:
        print(f"Error with CV2 enhancement: {e}")
        return enhance_basic(input_path, output_path)


def enhance_basic(input_path, output_path, scale=4):
    """Basic enhancement using PIL (fallback)"""
    print(f"Enhancing image with PIL (basic {scale}x upscale)...")

    try:
        img = Image.open(input_path)

        # Get current size
        width, height = img.size

        # Calculate new size
        new_width = width * scale
        new_height = height * scale

        # Resize with high quality
        output_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Enhance sharpness
        enhancer = ImageEnhance.Sharpness(output_img)
        output_img = enhancer.enhance(1.5)

        # Enhance contrast slightly
        enhancer = ImageEnhance.Contrast(output_img)
        output_img = enhancer.enhance(1.1)

        # Enhance color vibrancy
        enhancer = ImageEnhance.Color(output_img)
        output_img = enhancer.enhance(1.1)

        output_img.save(output_path, "PNG", quality=95)
        print(f"Saved enhanced image to: {output_path}")
        return True
    except Exception as e:
        print(f"Error in basic enhancement: {e}")
        return False


def main():
    # Paths
    input_logo = "/home/naresh/Projects/figma-clone/axonforge/packages/core/features/topbar/components/logo.png"
    no_bg_path = "/home/naresh/Projects/bgremover-image/logo_no_bg.png"
    final_path = "/home/naresh/Projects/bgremover-image/logo_enhanced.png"

    print("=" * 50)
    print("AxonForge Logo Processor")
    print("=" * 50)

    # Step 1: Remove background
    print("\n[Step 1] Removing background...")
    if remove_background(input_logo, no_bg_path):
        print("✓ Background removed successfully!")
    else:
        print("✗ Failed to remove background")
        sys.exit(1)

    # Step 2: Enhance image quality
    print("\n[Step 2] Enhancing image quality (4x upscale)...")
    if enhance_with_cv2(no_bg_path, final_path, scale=4):
        print("✓ Image enhanced successfully!")
    else:
        print("✗ Failed to enhance image")
        sys.exit(1)

    # Verify output
    print("\n[Step 3] Verifying output...")
    if os.path.exists(final_path):
        final_img = Image.open(final_path)
        print(f"✓ Final logo size: {final_img.size[0]}x{final_img.size[1]}")
        print(f"✓ Final logo path: {final_path}")
    else:
        print("✗ Output file not found")
        sys.exit(1)

    print("\n" + "=" * 50)
    print("Processing complete!")
    print(f"No background: {no_bg_path}")
    print(f"Enhanced: {final_path}")
    print("=" * 50)


if __name__ == "__main__":
    main()
