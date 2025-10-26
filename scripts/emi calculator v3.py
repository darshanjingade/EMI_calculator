import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
import logging
from PIL import Image, ImageDraw, ImageFont
import configparser
from datetime import datetime

# Get current date and time
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# -----------------------------
# Configurations (Parameters of client_config.cfg)
# -----------------------------

config = configparser.ConfigParser()
config.read("../config/client_config.cfg")

# Logo info
text = config['LOGO']['text']
text_color = tuple(int(x) for x in config['LOGO']['text_color'].split(','))
shadow_color = tuple(int(x) for x in config['LOGO']['shadow_color'].split(','))
logo_name = "../media/images/"+ text + "_logo.png"
show_logo = config['LOGO']['show_logo']

# Seal info
seal_name = config['SEAL']['seal_name']
show_seal = config['SEAL']['show_seal']

# Signature info
signature_path = config['SIGNATURE']['signature_path']
show_signature = config['SIGNATURE']['show_signature']

# PDF & layout
logo_path = logo_name
seal_path = config['SEAL']['seal_name']
page_margin_left = int(config['PDF_LAYOUT']['page_margin_left'])
page_margin_right = int(config['PDF_LAYOUT']['page_margin_right'])
row_height = int(config['PDF_LAYOUT']['row_height'])
column_widths = [int(x) for x in config['PDF_LAYOUT']['column_widths'].split(',')]

# Company Info
company_name = config['COMPANY_INFO']['company_name']
company_address = config['COMPANY_INFO']['company_address']
company_email = config['COMPANY_INFO']['company_email']
company_phone = config['COMPANY_INFO']['company_phone']

# -----------------------------
# Configurations (Parameters of loan_details.cfg)
# -----------------------------

config.read("../config/loan_details.cfg")

# Loan parameters
principal = float(config['LOAN']['principal'])
annual_rate = float(config['LOAN']['annual_rate'])
tenure_years = int(config['LOAN']['tenure_years'])
preclosure_amount = float(config['LOAN']['preclosure_amount'])
prepayment_interval = int(config['LOAN']['prepayment_interval'])
with_pre_closure = config['LOAN']['with_pre_closure']
filename = config['LOAN']['filename']

# -------------------------------
# Logo generation
# -------------------------------

if show_logo == 'Y':

    # Create an image (transparent background)
    width, height = 200, 100
    image = Image.new("RGBA", (width, height), (255, 255, 255, 0))

    draw = ImageDraw.Draw(image)

    # Choose font and size (you can download a font and use its path)
    # On Windows, you might find fonts in C:\Windows\Fonts\
    try:
        font = ImageFont.truetype("arialbd.ttf", 80)  # Arial Bold, fallback if available
    except:
        font = ImageFont.load_default()

    # Position text in the center with shadow effect
    x, y = 20, 5

    # Draw shadow
    draw.text((x+2, y+2), text, font=font, fill=shadow_color)
    # Draw main text
    draw.text((x, y), text, font=font, fill=text_color)

    # Optional: draw a rounded rectangle background (white with some transparency)
    # Uncomment if you want a background box
    # from PIL import ImageFilter
    # bg_color = (255, 255, 255, 200)
    # rect_x0, rect_y0, rect_x1, rect_y1 = 5, 5, width - 5, height - 5
    # draw.rounded_rectangle([rect_x0, rect_y0, rect_x1, rect_y1], radius=20, fill=bg_color)

    # Save logo
    image.save(logo_name)

    print("Logo saved as ",logo_name)

# ------------------------------
# Seal Generation
# ------------------------------

if show_seal == 'Y':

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
    seal.save(seal_name, "PNG")
    print("Rectangular seal generated: ",seal_name)

# -------------------------------------------
# EMI calculation based on tenure and percent
# --------------------------------------------

def calculate_emi(principal, annual_rate, tenure_years):
    R = (annual_rate / 100) / 12   # monthly interest rate (decimal)
    N = tenure_years * 12          # total months
    emi = (principal * R * (1 + R) ** N) / ((1 + R) ** N - 1)
    return round(emi, 2), R, N

# Get EMI & monthly rate
emi, monthly_rate, loan_period_months = calculate_emi(principal, annual_rate, tenure_years)

# -----------------------------
# Amortization Schedule Logic
# -----------------------------

def create_amortization_schedule(principal, emi, monthly_rate, loan_period_months, preclosure_amount=None, prepayment_interval=12, prepay=False):
    data = {
        'Month': [], 'EMI': [], 'Principal Paid': [], 'Interest Paid': [],
        'Remaining Principal': [], 'Prepayment': [],
    }
    remaining = principal
    month = 1
    total_interest_paid = 0
    total_amount_paid = 0
    while month <= loan_period_months and remaining > 0:
        interest = remaining * monthly_rate
        total_due = remaining + interest
        if total_due <= emi:
            emi_actual = total_due
            principal_part = remaining
            interest_part = emi_actual - principal_part
            remaining = 0
        else:
            emi_actual = emi
            interest_part = interest
            principal_part = emi_actual - interest_part
            remaining -= principal_part

        prepayment = 0
        total_interest_paid += interest_part
        if prepay and month % prepayment_interval == 0 and remaining > 0:
            prepay_amount = min(preclosure_amount, remaining)
            remaining -= prepay_amount
            prepayment = prepay_amount

        data['Month'].append(month)
        data['EMI'].append(round(emi_actual, 2))
        data['Principal Paid'].append(round(principal_part, 2))
        data['Interest Paid'].append(round(interest_part, 2))
        data['Remaining Principal'].append(round(max(remaining, 0), 2))
        data['Prepayment'].append(round(prepayment, 2))

        if remaining <= 0:
            break
        month += 1
    total_amount_paid = total_interest_paid + principal
    return pd.DataFrame(data)

# -----------------------------
# PDF Generation
# -----------------------------

def generate_pdf(df_without, df_with=None, filename="amortization_schedule.pdf"):
    if not filename:
        filename = "amortization_schedule.pdf"
    filepath = "../generated_pdf/" + timestamp + "-" + filename
    c = canvas.Canvas(filepath, pagesize=letter)
    width, height = letter
    page_number = 1

    def draw_footer(pageno):
        c.setFont("Helvetica", 9)
        c.drawRightString(width - page_margin_right, 20, f"Page {pageno}")

    def draw_loan_details():
        # --- Loan Details Left Section ---
        c.setFont("Helvetica-Bold", 14)
        c.drawString(page_margin_left, height - 50, "Loan Details:")

        c.setFont("Helvetica", 10)
        c.drawString(page_margin_left, height - 70, f"Principal Amount: {principal:,.2f} Rs")
        c.drawString(page_margin_left, height - 90, f"Monthly EMI: {emi:,.2f} Rs")
        c.drawString(page_margin_left, height - 110, f"Interest Rate (Annual): {monthly_rate * 12 * 100:.2f}%")
        c.drawString(page_margin_left, height - 130, f"Loan Period: {loan_period_months // 12} years ({loan_period_months} months)")
        if with_pre_closure in ['Y', 'B']:
            c.drawString(page_margin_left, height - 150, f"Preclosure Amount per year: {preclosure_amount:,.2f} Rs")

        c.line(page_margin_left, height - 160, width - page_margin_right, height - 160)

        # --- Logo + Company Info on Top-Right ---
        logo_width = 100
        logo_height = 40
        logo_x = width - logo_width - page_margin_right
        logo_y = height - 60

        try:
            if show_logo == 'Y':
                c.drawImage(logo_path, logo_x, logo_y, width=logo_width, height=logo_height, preserveAspectRatio=True)
        except Exception as e:
            logger.warning(f"Logo not found or error drawing logo: {e}")

        # Company Info below logo
        text_y_start = logo_y - 5
        line_spacing = 12

        c.setFont("Helvetica-Bold", 10)
        c.drawRightString(width - page_margin_right, text_y_start, company_name)
        c.setFont("Helvetica", 9)
        c.drawRightString(width - page_margin_right, text_y_start - line_spacing, company_address)
        c.drawRightString(width - page_margin_right, text_y_start - 2 * line_spacing, f"Email: {company_email}")
        c.drawRightString(width - page_margin_right, text_y_start - 3 * line_spacing, f"Phone: {company_phone}")

    def draw_table(df, title, show_loan_details=False):
        nonlocal page_number
        rows = df.values.tolist()
        headers = list(df.columns)
        total_rows = len(rows)
        global_row_index = 0
        page = 0

        # Compute totals
        total_interest_paid = df['Interest Paid'].sum()
        total_principal_paid = df['Principal Paid'].sum()
        total_amount_paid = total_interest_paid + total_principal_paid

        while global_row_index < total_rows:
            page += 1
            c.setFont("Helvetica", 10)

            if page == 1 and show_loan_details:
                draw_loan_details()
                y = height - 180
                max_rows = int((height - 180 - 60) / row_height)
            else:
                y = height - 50
                max_rows = int((height - 50 - 60) / row_height)

            if page == 1:
                c.setFont("Helvetica-Bold", 12)
                c.drawString(page_margin_left, y, title)
                c.setFont("Helvetica", 10)
                y -= row_height

            # Draw top horizontal line above headers (shifted 3 pts up)
            header_top_y = y + 10
            c.setStrokeColor(colors.black)
            c.setLineWidth(1)
            c.line(page_margin_left, header_top_y, width - page_margin_right, header_top_y)

            # Draw table headers bold and centered horizontally
            c.setFont("Helvetica-Bold", 10)
            for j, header in enumerate(headers):
                start_x = page_margin_left + sum(column_widths[:j])
                col_width = column_widths[j]
                text_width = c.stringWidth(str(header), "Helvetica-Bold", 10)
                text_x = start_x + (col_width - text_width) / 2
                c.drawString(text_x, y, str(header))

            # Draw bottom horizontal line below headers (also shifted up by 3 pts)
            header_bottom_y = y - row_height + 11
            c.line(page_margin_left, header_bottom_y, width - page_margin_right, header_bottom_y)

            c.setFont("Helvetica", 10)
            y -= row_height

            rows_on_this_page = 0
            while rows_on_this_page < max_rows and global_row_index < total_rows:
                row = rows[global_row_index]
                current_month = row[0]
                is_year_end = current_month % 12 == 0
                needed_space = row_height + (20 if is_year_end else 0)

                if y - needed_space < 60:
                    break

                for j, cell in enumerate(row):
                    x_pos = page_margin_left + sum(column_widths[:j])
                    if j == 0:
                        # Left align month
                        c.drawString(x_pos, y, str(cell))
                    else:
                        # Right align values with "Rs" at end
                        c.drawRightString(x_pos + column_widths[j] - 5, y, f"{cell:,.2f} Rs")
                y -= row_height

                if is_year_end:
                    line_y = y - 5 + 10
                    c.setStrokeColor(colors.lightgrey)
                    c.line(page_margin_left, line_y, width - page_margin_right, line_y)
                    c.setStrokeColor(colors.black)
                    c.setFont("Helvetica-Oblique", 9)
                    c.drawString(page_margin_left + 5, line_y - 12, f"End of Year {current_month // 12}")
                    c.setFont("Helvetica", 10)
                    y = line_y - 26 

                global_row_index += 1
                rows_on_this_page += 1
            
            # Draw Totals at the end of last page
            if global_row_index >= total_rows:
                y -= 20  # space after the last row
                c.setFont("Helvetica-Bold", 10)
                # Each total on its own line
                c.drawString(page_margin_left, y, f"Total Interest: {total_interest_paid:,.2f} Rs")
                y -= row_height  # move down for next line
                c.drawString(page_margin_left, y, f"Total Amount need to Pay: {total_amount_paid:,.2f} Rs")
                y -= row_height + 50  # extra spacing before seal

                # --- Draw Seal ONLY on the last page ---
                if not show_loan_details or with_pre_closure != 'B':
                    try:
                        if show_seal == 'Y':
                            seal_width = 250  # adjust as needed
                            seal_height = 120
                            seal_x = width - page_margin_right - seal_width
                            seal_y = y - seal_height  # position below totals
                            c.drawImage(seal_path, seal_x, seal_y, width=seal_width, height=seal_height, preserveAspectRatio=True, mask='auto')

                        # --- Draw Signature PNG on top of the seal ---
                        if show_signature == 'Y':
                            signature_width = 120  # adjust signature size
                            signature_height = 40
                            sig_x = seal_x + (seal_width - signature_width)/2  # center signature over seal
                            sig_y = seal_y + (seal_height - signature_height)*1.3  # vertically centered on seal
                            c.drawImage(signature_path, sig_x, sig_y, width=signature_width, height=signature_height, mask='auto')
                            print('signature added')
                    except Exception as e:
                        logger.warning(f"Seal not found or error drawing seal: {e}")

            draw_footer(page_number)
            page_number += 1

            if global_row_index < total_rows:
                c.showPage()

    # === Generate content ===
    if with_pre_closure == 'B':
        # Only show loan details once
        draw_table(df_without, "Amortization Schedule Without Prepayment", show_loan_details=True)
        c.showPage()
        draw_table(df_with, "Amortization Schedule With Prepayment", show_loan_details=False)
    elif with_pre_closure == 'Y':
        draw_table(df_with, "Amortization Schedule With Prepayment", show_loan_details=True)
    else:
        draw_table(df_without, "Amortization Schedule Without Prepayment", show_loan_details=True)

    # Save PDF
    c.save()

# ---------------------------------
# delete the generated png images
# ---------------------------------

import os

def delete_png(pngname):
    # Check if file exists and delete
    if os.path.exists(pngname):
        os.remove(pngname)
        print(f"Deleted file: {pngname}")
    else:
        print(f"File not found: {pngname}")

if show_seal == 'Y':
    delete_png(seal_path)
if show_logo == 'Y':
    delete_png(logo_path)


# -----------------------------
# Main Execution
# -----------------------------

df_without = create_amortization_schedule(principal, emi, monthly_rate, loan_period_months, preclosure_amount=None, prepayment_interval=prepayment_interval, prepay=False)
df_with = create_amortization_schedule(principal, emi, monthly_rate, loan_period_months, preclosure_amount=preclosure_amount, prepayment_interval=prepayment_interval, prepay=True)

generate_pdf(df_without, df_with, filename=filename)
print("PDF generated as ",filename)




