import barcode
from barcode.writer import ImageWriter
from io import BytesIO
from PIL import Image

class BarcodeGenerator:
    def __init__(self):
        self.format = 'code128'
        self.writer = ImageWriter()

    def generate_barcode(self, isbn_data):
        try:
            barcode_instance = barcode.get(
                self.format,
                isbn_data,
                writer=self.writer)
            output = BytesIO()
            barcode_instance.write(output, options={
                'module_width': 0.5,
                'module_height': 15,
                'font_size': 12,
                'text_distance': 5,
                'background': '#FFFFFF',
                'foreground': '#DC143C'})

            output.seek(0)
            img = Image.open(output)
            if img.mode == 'RGBA':
                rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                rgb_img.paste(img, mask=img.split()[3])
                img = rgb_img
            img = img.resize((300, 150), Image.Resampling.LANCZOS)
            return img
        except Exception as e:
            raise Exception(f"Error generating barcode: {str(e)}")