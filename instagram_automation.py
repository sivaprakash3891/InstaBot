"""
Instagram Lifestyle/Fashion Auto-Post Automation
================================================
This script:
1. Uses Claude AI to generate a daily fashion/lifestyle caption + hashtags
2. Uses Stability AI to generate a matching image
3. Posts it automatically to Instagram via the Graph API

Requirements:
    pip install anthropic requests python-dotenv pillow

Setup:
    Create a .env file in the same folder with:
        ANTHROPIC_API_KEY=your_key
        STABILITY_API_KEY=your_key
        INSTAGRAM_ACCOUNT_ID=your_account_id
        INSTAGRAM_ACCESS_TOKEN=your_access_token
"""

import os
import time
import base64
import requests
from datetime import datetime
from dotenv import load_dotenv
import anthropic

# ── Load environment variables ──────────────────────────────────────────────
load_dotenv()

ANTHROPIC_API_KEY       = os.getenv("ANTHROPIC_API_KEY")
STABILITY_API_KEY       = os.getenv("STABILITY_API_KEY")
INSTAGRAM_ACCOUNT_ID    = os.getenv("INSTAGRAM_ACCOUNT_ID")
INSTAGRAM_ACCESS_TOKEN  = os.getenv("INSTAGRAM_ACCESS_TOKEN")

# ── Configuration ────────────────────────────────────────────────────────────
# Themes rotate daily so content stays fresh
DAILY_THEMES = [
    "minimalist chic outfit with neutral tones",
    "bold streetwear look with vibrant colors",
    "elegant evening fashion with soft lighting",
    "casual boho lifestyle aesthetic",
    "luxury fashion flat lay with accessories",
    "cozy autumn wardrobe essentials",
    "summer beach lifestyle and fashion",
]

IMAGE_HOST_URL = "https://tmpfiles.org/api/v1/upload"  # Free temporary image host
# For production, replace with: AWS S3, Cloudinary, or Imgur


# ── Step 1: Generate Caption with Claude ────────────────────────────────────
def generate_caption(theme: str) -> str:
    """Use Claude to write an engaging Instagram caption with hashtags."""
    print(f"✏️  Generating caption for theme: {theme}")

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=400,
        messages=[
            {
                "role": "user",
                "content": (
                    f"Write an engaging Instagram caption for a lifestyle/fashion post about: {theme}.\n\n"
                    "Requirements:\n"
                    "- 2-3 short punchy sentences max\n"
                    "- Trendy, authentic Gen-Z/Millennial tone\n"
                    "- End with 15-20 relevant hashtags\n"
                    "- Include 2-3 emojis naturally\n"
                    "- Do NOT include any intro like 'Here is your caption'\n"
                    "Just output the caption text directly."
                ),
            }
        ],
    )

    caption = message.content[0].text.strip()
    print(f"✅ Caption generated ({len(caption)} chars)")
    return caption


# ── Step 2: Generate Image with Stability AI ────────────────────────────────
def generate_image(theme: str) -> str:
    """Generate a fashion/lifestyle image using Stability AI. Returns local file path."""
    print(f"🎨 Generating image for theme: {theme}")

    url = "https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image"

    prompt = (
        f"Professional Instagram fashion photography, {theme}, "
        "high quality, editorial style, perfect lighting, aesthetic composition, "
        "magazine worthy, 4K, vibrant colors, lifestyle photography"
    )

    payload = {
        "text_prompts": [
            {"text": prompt, "weight": 1},
            {"text": "blurry, low quality, watermark, ugly, distorted", "weight": -1},
        ],
        "cfg_scale": 7,
        "height": 1024,
        "width": 1024,
        "steps": 30,
        "samples": 1,
    }

    headers = {
        "Authorization": f"Bearer {STABILITY_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()

    data = response.json()
    image_data = base64.b64decode(data["artifacts"][0]["base64"])

    # Save image locally
    filename = f"post_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    filepath = os.path.join(os.path.dirname(__file__), filename)
    with open(filepath, "wb") as f:
        f.write(image_data)

    print(f"✅ Image saved: {filepath}")
    return filepath


# ── Step 3: Upload Image to a Public URL ────────────────────────────────────
def upload_image_to_host(filepath: str) -> str:
    """
    Upload the image to a temporary public host so Instagram can fetch it.
    
    For production use, replace this with:
    - Cloudinary: https://cloudinary.com (free tier available)
    - AWS S3 with public bucket
    - Imgur API
    """
    print(f"☁️  Uploading image to public host...")

    with open(filepath, "rb") as f:
        response = requests.post(IMAGE_HOST_URL, files={"file": f})

    response.raise_for_status()
    data = response.json()

    # tmpfiles.org returns the URL in data.url
    public_url = data.get("data", {}).get("url", "")
    if not public_url:
        raise ValueError(f"Upload failed, response: {data}")

    print(f"✅ Image hosted at: {public_url}")
    return public_url


# ── Step 4: Post to Instagram ────────────────────────────────────────────────
def post_to_instagram(image_url: str, caption: str) -> str:
    """Post image + caption to Instagram using the Graph API."""
    print(f"📸 Posting to Instagram...")

    base = f"https://graph.facebook.com/v19.0/{INSTAGRAM_ACCOUNT_ID}"

    # Step 4a: Create a media container
    container_resp = requests.post(
        f"{base}/media",
        data={
            "image_url": image_url,
            "caption": caption,
            "access_token": INSTAGRAM_ACCESS_TOKEN,
        },
    )
    container_resp.raise_for_status()
    container_id = container_resp.json()["id"]
    print(f"   Media container created: {container_id}")

    # Step 4b: Wait for container to be ready
    time.sleep(5)

    # Step 4c: Publish the container
    publish_resp = requests.post(
        f"{base}/media_publish",
        data={
            "creation_id": container_id,
            "access_token": INSTAGRAM_ACCESS_TOKEN,
        },
    )
    publish_resp.raise_for_status()
    post_id = publish_resp.json()["id"]

    print(f"✅ Posted successfully! Post ID: {post_id}")
    return post_id


# ── Main: Run the full pipeline ──────────────────────────────────────────────
def run_daily_post():
    print("\n" + "=" * 50)
    print(f"🚀 Starting Instagram Auto-Post | {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 50)

    # Pick today's theme (rotates through the list by day of year)
    day_index = datetime.now().timetuple().tm_yday % len(DAILY_THEMES)
    theme = DAILY_THEMES[day_index]
    print(f"📅 Today's theme: {theme}\n")

    try:
        # 1. Generate caption
        caption = generate_caption(theme)
        print(f"\nCaption preview:\n{caption[:100]}...\n")

        # 2. Generate image
        image_path = generate_image(theme)

        # 3. Upload to public host
        image_url = upload_image_to_host(image_path)

        # 4. Post to Instagram
        post_id = post_to_instagram(image_url, caption)

        # 5. Cleanup local image file
        os.remove(image_path)
        print(f"\n🎉 Done! Post ID: {post_id}")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise


if __name__ == "__main__":
    run_daily_post()
