import unittest
from unittest.mock import patch

from gen_countdown_frames import cli


class TimestampAlignmentTests(unittest.TestCase):
    def render(self, timestamp, position, **options):
        # Simulate a proportional font without depending on installed fonts.
        def width(text):
            return sum({"1": 4, ":": 3}.get(char, 10) for char in text)

        colons = []

        def record_text(xy, text, fill, font):
            if ":" in text:
                colons.append((xy[0] + width(text.split(":")[0]), xy[1]))

        with patch.object(cli.ImageDraw, "Draw") as draw, patch.object(cli.Image.Image, "save"):
            draw.return_value.textbbox.side_effect = lambda xy, text, font: (0, 2, width(text), 12)
            draw.return_value.text.side_effect = record_text
            cli.gen_timestamp_image(
                width=200,
                height=100,
                font=None,
                font_color="white",
                shadow_color="black",
                shadow_offset=2,
                timestamp=timestamp,
                position=position,
                baseline=0,
                ring_height=80,
                ring_thickness=8,
                ring_color="white",
                arc_fraction=0,
                enable_ring=False,
                disable_text=False,
                file_name="unused.png",
                **options,
            )
        return colons

    def test_proportional_digits_keep_colon_and_shadow_in_place(self):
        for position in ("tl", "t", "tr", "l", "c", "r", "bl", "b", "br"):
            with self.subTest(position=position):
                reference = self.render("8:58", position)
                self.assertEqual(len(reference), 2)
                self.assertEqual(self.render("1:58", position), reference)
                self.assertEqual(self.render("8:11", position), reference)
                shadow, text = reference
                self.assertEqual(shadow, (text[0] + 2, text[1] + 2))

    def test_omitted_leading_zero_keeps_its_space(self):
        self.assertEqual(
            self.render("10:00", "c", minute_digits=2),
            self.render("9:59", "c", minute_digits=2),
        )
