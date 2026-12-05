from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


DATA = Path(__file__).resolve().parent
SIZE = (720, 405)
INK = "#edf3ff"
MUTED = "#a7b9d4"


def label(draw, position, text, size=22, fill=INK):
    draw.text(position, text, fill=fill, font=ImageFont.load_default(size=size))


def frame(game, section):
    image = Image.new("RGB", SIZE, "#101827")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 719, 64), fill="#1c2c43")
    label(draw, (28, 18), game, 25)
    label(draw, (30, 90), section, 20, MUTED)
    return image, draw


def receipt(section):
    image, draw = frame("Sky Island", section)
    draw.rounded_rectangle((140, 126, 580, 359), radius=18, fill="#20314b")
    label(draw, (170, 151), "Payment successful", 30, "#7eebba")
    label(draw, (170, 220), "Gem balance: unchanged")
    label(draw, (170, 293), "Error code: PAY-302", 24, "#ff9e9e")
    return image


def loading(spinner_start):
    image = Image.new("RGB", SIZE, "#000000")
    draw = ImageDraw.Draw(image)
    draw.ellipse((333, 149, 387, 203), outline="#222936", width=5)
    draw.arc(
        (333, 149, 387, 203), spinner_start, spinner_start + 87,
        fill="#a7b9d4", width=5,
    )
    label(draw, (314, 228), "Loading...", 21)
    label(draw, (255, 267), "Sky Island logo finished", 17, MUTED)
    return image


def daily():
    image, draw = frame("Sky Island", "Daily reward")
    draw.rounded_rectangle((140, 138, 580, 350), radius=18, fill="#20314b")
    label(draw, (224, 165), "Next daily reward")
    label(draw, (222, 219), "24:00:00", 59, "#f6c97a")
    return image


def settings():
    image, draw = frame("Sky Island", "Settings / Thai")
    draw.rounded_rectangle((140, 135, 580, 349), radius=18, fill="#20314b")
    label(draw, (168, 159), "Language: Thai (TH)")
    draw.rectangle((168, 219, 530, 242), fill="#0f192b", outline="#607691")
    row = Image.new("RGB", (358, 20), "#0f192b")
    row_draw = ImageDraw.Draw(row)
    label(row_draw, (8, -5), "Settings label exceeds the field", 28)
    image.paste(row, (170, 221))
    return image


def bridge():
    image, draw = frame("Forest Rally", "Canyon")
    draw.polygon([(0, 125), (299, 182), (181, 405), (0, 405)], fill="#624938")
    draw.polygon([(720, 123), (471, 180), (564, 405), (720, 405)], fill="#624938")
    draw.rectangle((175, 187, 567, 233), fill="#98714e")
    for x in range(185, 567, 22):
        draw.line((x, 187, x, 233), fill="#513b2d", width=3)
    draw.rounded_rectangle((324, 262, 398, 296), radius=8, fill="#ee775e")
    draw.rectangle((345, 267, 376, 280), fill="#334960")
    label(draw, (248, 326), "Car below the wooden bridge", 19)
    return image


def minimap():
    image, draw = frame("Forest Rally", "Race HUD")
    draw.rounded_rectangle((445, 132, 681, 330), radius=12, fill="#254235")
    draw.line(
        [(465, 287), (517, 244), (484, 190), (586, 168), (650, 225), (615, 304)],
        fill="#c7d6b0",
        width=9,
    )
    draw.rounded_rectangle((414, 157, 637, 215), radius=8, fill="#0c1421")
    label(draw, (432, 171), "Lap timer", 28)
    label(draw, (537, 296), "Minimap", 20)
    return image


def main():
    shots = {
        "sky": {
            "R01": receipt("Gem shop"),
            "R05": receipt("Gem shop / Receipt"),
            "R06": loading(190),
            "R10": loading(235),
            "R14": daily(),
            "R15": settings(),
        },
        "forest": {"F01": bridge(), "F04": minimap()},
    }
    for game, images in shots.items():
        folder = DATA / game / "shots"
        folder.mkdir(parents=True, exist_ok=True)
        for report_id, image in images.items():
            image.save(folder / f"{report_id}.png")


if __name__ == "__main__":
    main()
