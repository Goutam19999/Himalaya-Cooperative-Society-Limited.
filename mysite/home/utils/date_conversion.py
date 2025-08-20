import nepali_datetime
import datetime

def bs_to_ad(bs_date_str):
    try:
        y, m, d = map(int, bs_date_str.split('-'))
        bs_date = nepali_datetime.date(y, m, d)
        ad_date = bs_date.to_datetime_date()
        return ad_date
    except Exception as e:
        print(f"Error converting BS to AD: {e} (input was '{bs_date_str}')")
        return None

def ad_to_bs(ad_date):
    if isinstance(ad_date, datetime.date):
        try:
            bs_date = nepali_datetime.date.from_datetime_date(ad_date)
            return bs_date
        except Exception as e:
            print(f"Error converting AD to BS: {e} (input was '{ad_date}')")
            return None
    return None
def get_bs_month_name(bs_date):
    # nepali_datetime.date.month returns month number 1-12
    # You can map month number to Nepali month names:
    nepali_months = [
        "Baishakh", "Jestha", "Ashadh", "Shrawan", "Bhadra", "Ashwin",
        "Kartik", "Mangsir", "Poush", "Magh", "Falgun", "Chaitra"
    ]
    if bs_date and 1 <= bs_date.month <= 12:
        return nepali_months[bs_date.month - 1]
    return ""

def get_en_month_name(ad_date):
    if ad_date:
        return ad_date.strftime("%B")
    return ""
