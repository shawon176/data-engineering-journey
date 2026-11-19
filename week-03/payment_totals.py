import os
import my_tools

PATH = os.path.expanduser(
    "~/de-bootcamp/ostad-de-bootcamp/module-02/data/raw_sales.txt"
)

with open(PATH, encoding="utf-8") as fh:
    lines = fh.read().strip().split("\n")


#  লেভেল ১ — 

bkash_total = 0.0
bkash_count = 0

nagad_total = 0.0
nagad_count = 0

card_total = 0.0
card_count = 0

rocket_total = 0.0
rocket_count = 0

cod_total = 0.0
cod_count = 0

for raw in lines:
    parts   = raw.split(";")
    amount  = float(parts[5].strip().replace("৳", "").replace(",", ""))
    payment = parts[6].strip().lower()
    status  = parts[7].strip().lower()


    if status == "cancelled":
          continue

    if payment == "bkash":
          bkash_total = bkash_total + amount
          bkash_count = bkash_count + 1
    
    elif payment == "nagad":
          nagad_total = nagad_total + amount
          nagad_count = nagad_count + 1
   
    elif payment == "card":
          card_total = card_total + amount
          card_count = card_count + 1
   
    elif payment == "rocket":
          rocket_total = rocket_total + amount
          rocket_count = rocket_count + 1
   
    else:
          cod_total = cod_total + amount
          cod_count = cod_count + 1

total = bkash_total + nagad_total + card_total + rocket_total + cod_total

print("লেভেল ১:\n")
print("payment ধরে হিসাব (বাতিল বাদে)\n")
print(f"bkash  {bkash_count}টা  ৳{bkash_total:.2f}")
print(f"nagad  {nagad_count}টা  ৳{nagad_total:.2f}")
print(f"card  {card_count}টা  ৳{card_total:.2f}")
print(f"rocket  {rocket_count}টা  ৳{rocket_total:.2f}")
print(f"cash on delivery  {cod_count}টা  ৳{cod_total:.2f}")
print()
print(f"সব মিলিয়ে: ৳{total:.2f}")


#  লেভেল ২ — 

# def clean_amount(text):
#       return float(text.strip().replace("৳", "").replace(",", ""))

# def taka(amount):
#       return f"৳{amount: .2f}"

# def read_lines(path):
#      with open(path, encoding="utf-8") as fh:
#         return fh.read().strip().split("\n")

def main():

    def clean_amount(text):
      return float(text.strip().replace("৳", "").replace(",", ""))

    def taka(amount):
      return f"৳{amount: .2f}"

    def read_lines(path):
     with open(path, encoding="utf-8") as fh:
        return fh.read().strip().split("\n")

    lines = read_lines(PATH)

    bkash_total = 0.0
    bkash_count = 0

    nagad_total = 0.0
    nagad_count = 0

    card_total = 0.0
    card_count = 0

    rocket_total = 0.0
    rocket_count = 0

    cod_total = 0.0
    cod_count = 0

    for raw in lines:

        parts = raw.split(";")

        amount = clean_amount(parts[5])
        payment = parts[6].strip().lower()
        status = parts[7].strip().lower()

        if status == "cancelled":
                  continue
        
        if payment == "bkash":
                  bkash_total = bkash_total + amount
                  bkash_count = bkash_count + 1
            
        elif payment == "nagad":
                  nagad_total = nagad_total + amount
                  nagad_count = nagad_count + 1
           
        elif payment == "card":
                  card_total = card_total + amount
                  card_count = card_count + 1
           
        elif payment == "rocket":
                  rocket_total = rocket_total + amount
                  rocket_count = rocket_count + 1
           
        else:
                  cod_total = cod_total + amount
                  cod_count = cod_count + 1
        
    total = bkash_total + nagad_total + card_total + rocket_total + cod_total
   

    print("\n\nলেভেল ২:\n")
    print("payment ধরে হিসাব (বাতিল বাদে)\n")
    print(f"{'bkash':<20} {bkash_count:>3}টা  {taka(bkash_total):>12}")
    print(f"{'nagad':<20} {nagad_count:>3}টা  {taka(nagad_total):>12}")
    print(f"{'card':<20} {card_count:>3}টা  {taka(card_total):>12}")
    print(f"{'rocket':<20} {rocket_count:>3}টা  {taka(rocket_total):>12}")
    print(f"{'cash on delivery':<20} {cod_count:>3}টা  {taka(cod_total):>12}")
    print()
    print(f"সব মিলিয়ে: ৳{total:.2f}\n\n")


#  লেভেল ৩ — 

def level_3():

    lines = my_tools.read_lines(PATH)

    bkash_total = 0.0
    bkash_count = 0

    nagad_total = 0.0
    nagad_count = 0

    card_total = 0.0
    card_count = 0

    rocket_total = 0.0
    rocket_count = 0

    cod_total = 0.0
    cod_count = 0

    for raw in lines:

        parts = raw.split(";")

        amount = my_tools.clean_amount(parts[5])
        payment = parts[6].strip().lower()
        status = parts[7].strip().lower()

        if status == "cancelled":
                  continue
        
        if payment == "bkash":
                  bkash_total = bkash_total + amount
                  bkash_count = bkash_count + 1
            
        elif payment == "nagad":
                  nagad_total = nagad_total + amount
                  nagad_count = nagad_count + 1
           
        elif payment == "card":
                  card_total = card_total + amount
                  card_count = card_count + 1
           
        elif payment == "rocket":
                  rocket_total = rocket_total + amount
                  rocket_count = rocket_count + 1
           
        else:
                  cod_total = cod_total + amount
                  cod_count = cod_count + 1
        
    total = bkash_total + nagad_total + card_total + rocket_total + cod_total
   

    print("\n\nলেভেল 3:\n")
    print("payment ধরে হিসাব (বাতিল বাদে)\n")
    print(f"{'bkash':<20} {bkash_count:>3}টা  {my_tools.taka(bkash_total):>12}")
    print(f"{'nagad':<20} {nagad_count:>3}টা  {my_tools.taka(nagad_total):>12}")
    print(f"{'card':<20} {card_count:>3}টা  {my_tools.taka(card_total):>12}")
    print(f"{'rocket':<20} {rocket_count:>3}টা  {my_tools.taka(rocket_total):>12}")
    print(f"{'cash on delivery':<20} {cod_count:>3}টা  {my_tools.taka(cod_total):>12}")
    print()
    print(f"সব মিলিয়ে: ৳{total:.2f}")



# বোনাস লেভেল

def mostOrderDate():

    date1 = 0
    date2 = 0
    date3 = 0
    date4 = 0
    date5 = 0

    date1_name = ""
    date2_name = ""
    date3_name = ""
    date4_name = ""
    date5_name = ""

    for raw in lines:

        parts = raw.split(";")

        date = parts[1].strip()
        amount = float(parts[5].strip().replace("৳", "").replace(",", ""))
        status = parts[7].strip().lower()

        if status in ("cancelled", "returned"):
              continue

        if date1_name == "" or date == date1_name:
            date1_name = date
            date1 += amount

        elif date2_name == "" or date == date2_name:
            date2_name = date
            date2 += amount

        elif date3_name == "" or date == date3_name:
            date3_name = date
            date3 += amount

        elif date4_name == "" or date == date4_name:
            date4_name = date
            date4 += amount

        elif date5_name == "" or date == date5_name:
            date5_name = date
            date5 += amount

    compare = date1
    best_date = date1_name

    if date2 > compare:
        compare = date2
        best_date = date2_name

    if date3 > compare:
        compare = date3
        best_date = date3_name

    if date4 > compare:
        compare = date4
        best_date = date4_name

    if date5 > compare:
        compare = date5
        best_date = date5_name

    print(f"\n\nসবচেয়ে বেশি বিক্রির তারিখ: {best_date}")
    print(f"মোট বিক্রি: ৳{compare:.2f}")

if __name__ == "__main__":
    main()
    level_3()
    mostOrderDate()
