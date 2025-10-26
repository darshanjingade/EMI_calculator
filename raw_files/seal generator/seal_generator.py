from PIL import Image, ImageDraw, ImageFont

# Image size
width, height = 800, 400
seal = Image.new("RGBA", (width, height), (255, 255, 255, 0))  # Transparent background
draw = ImageDraw.Draw(seal)

# Colors and fonts
blue = (0, 102, 204, 255)
font_company = ImageFont.truetype("arial.ttf", 45)
font_address = ImageFont.truetype("arial.ttf", 28)
font_signature = ImageFont.truetype("ariali.ttf", 70)  # Italic
font_sign_text = ImageFont.truetype("arial.ttf", 35)

# Company details
company_name = "★ Dream Junction Finance Pvt. Ltd. ★"
company_address = "123, Kumar Park, MG Road, Bengaluru - 560001"
company_email = "contact@dreamjunction.in"
company_phone = "+91-98765-43210"

# Draw company name at top
draw.text((width//2, 40), company_name, fill=blue, font=font_company, anchor="mm")

# Draw address below company name
draw.text((width//2, 110), company_address, fill=blue, font=font_address, anchor="mm")
draw.text((width//2, 150), company_email, fill=blue, font=font_address, anchor="mm")
draw.text((width//2, 190), company_phone, fill=blue, font=font_address, anchor="mm")

# Draw signature inside
# draw.text((width//2, height//2 + 40), "Authorised Sign", fill=blue, font=font_sign_text, anchor="mm")
# draw.text((width//2, height//2 - 30), "Signature", fill=blue, font=font_signature, anchor="mm")

# Save output
seal.save("dream_junction_seal_rect.png", "PNG")
print("Rectangular seal generated: dream_junction_seal_rect.png")
