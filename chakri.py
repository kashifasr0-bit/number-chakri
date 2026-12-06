

import os
import math
import random
import asyncio
from io import BytesIO

from PIL import Image, ImageDraw, ImageFont
from telegram import Bot

CHANNEL = "@sabkhelosabjeeto1"

SIZE = 600
CENTER = SIZE // 2

COLORS = [
    "#e53935", "#8e24aa", "#3949ab", "#039be5",
    "#00897b", "#7cb342", "#f9a825", "#ef6c00",
    "#6d4c41", "#546e7a"
]

def get_font(size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
    ]

    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()


def make_wheel():
    img = Image.new("RGBA", (SIZE, SIZE), "white")
    draw = ImageDraw.Draw(img)
    font = get_font(55)

    for i in range(10):
        start = -108 + i * 36
        end = start + 36

        draw.pieslice(
            (30, 30, 570, 570),
            start=start,
            end=end,
            fill=COLORS[i],
            outline="white",
            width=4
        )

        angle = math.radians(-90 + i * 36)
        x = CENTER + 175 * math.cos(angle)
        y = CENTER + 175 * math.sin(angle)
        number = str(i)

        box = draw.textbbox((0, 0), number, font=font)
        tw = box[2] - box[0]
        th = box[3] - box[1]

        draw.text(
            (x - tw / 2, y - th / 2 - box[1]),
            number,
            fill="white",
            font=font,
            stroke_width=2,
            stroke_fill="black"
        )

    draw.ellipse(
        (258, 258, 342, 342),
        fill="white",
        outline="black",
        width=4
    )

    return img


def make_gif(number):
    wheel = make_wheel()
    frames = []

    total_frames = 70
    total_rotation = 360 * 6 + 36 * number

    for frame_no in range(total_frames):
        t = frame_no / (total_frames - 1)
        eased = 1 - (1 - t) ** 3
        angle = total_rotation * eased

        rotated = wheel.rotate(
            angle,
            resample=Image.Resampling.BICUBIC
        )

        canvas = Image.new("RGBA", (700, 700), "white")
        canvas.alpha_composite(rotated, (50, 50))
        draw = ImageDraw.Draw(canvas)

        # Fixed pointer
        draw.polygon(
            [(325, 8), (375, 8), (350, 65)],
            fill="#111111",
            outline="white"
        )

        frames.append(
            canvas.convert("P", palette=Image.Palette.ADAPTIVE)
        )

    final_frame = frames[-1].copy()

    for _ in range(20):
        frames.append(final_frame.copy())

    output = BytesIO()
    frames[0].save(
        output,
        format="GIF",
        save_all=True,
        append_images=frames[1:],
        duration=90,
        loop=0,
        optimize=False
    )

    output.seek(0)
    output.name = "number_chakri.gif"

    return output


async def main():
    token = os.getenv("BOT_TOKEN")

    if not token:
        raise RuntimeError("BOT_TOKEN MISSING")

    number = random.randint(0, 9)
    gif = make_gif(number)

    async with Bot(token=token) as bot:
        # Send the moving wheel GIF
        await bot.send_animation(
            chat_id=CHANNEL,
            animation=gif,
            caption="🎡 NUMBER CHAKRI"
        )

        # Wait until the wheel has stopped
        await asyncio.sleep(6.5)

        # Send selected number
        await bot.send_message(
            chat_id=CHANNEL,
            text=f"🎯 आज का नंबर: {number}"
        )

    print("NUMBER CHAKRI GIF SENT")
    print("Selected Number:", number)


if __name__ == "__main__":
    asyncio.run(main())
