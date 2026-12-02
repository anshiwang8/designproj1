
"""
Joleen Sadek, Margarette Pangan, Jose Mella Iturra, Anshi Wang
McMaster University, ENG 1P13A (Team Mon-51)
Automated warehouse system handles orders, authentication, recepits, and robotic arm control.
"""

import random
import time
import bcrypt

# Constants
DEMO = False
TAX = 0.13 # Tax rate
CLOSE_DEGREES = -50 # Gripper closing angle
OPEN_DEGREES = 40 # Gripper opening angle
SPONGE_OPEN_DEGREES = 70 # Gripper opening angle for the sponge

# Coordinates mapping for the robotic arm: [above_location, at_location, [x, y, z]]
# Stores the arm positions for picking up each product
PICKUPS = {     "sponge": [[0.5884473216991395, 0.1507989039544394, 0.2280219987496367], [0.6147730076074684, 0.13264712580166743, 0.06785286082632172]],     "bottle": [[0.6015719196743794, 0.06626234267634908, 0.19200713358006094], [0.6172128390981779, 0.06511106449293433, 0.09406115024812703]],     "rook": [[0.5703820109633764, -0.0004375844412531608, 0.3444043409326233], [0.6200498449115226, -0.0004756885030024727, 0.06686442368434656]],     "d12": [[0.584674957510892, -0.06167857577544625, 0.3303368441222977], [0.61114963689828, -0.061628336486557064, 0.034753803177032166]],    "bowl": [[0.5779293885321944, -0.19048036425072518, 0.32230274286968447], [0.608702354370849, -0.19442894175490272, 0.03967169686671357]],      "witchhat": [[0.6115687403111961, -0.13490485150891646, 0.10601649853250439], [0.6115033513328971, -0.13390684103520195, 0.05977758472623165]],  }


# Coordinates mapping for the bin and home position
# Arm positions for placing products in the bin
ABOVE_BIN = [0.03987808867343497, -0.4032042933087282, 0.2491849473623479]
IN_BIN = [0.008822461398425529, -0.40344071641420926, 0.1384675709026016]

# Select file based on the demo mode toggle
if DEMO:
    USERS = "demo_users.csv"
    ORDERS = "demo_orders.csv"
else:
    USERS = "users.csv"
    ORDERS = "orders.csv"

## Function 1
def read_rows(file_name, mode="r"):
    """Reads rows from a CSV file.

    Parameters: file_name (str), mode (str)
    Inputs: CSV file from disk
    Outputs: None
    Returns: list of rows
    """

    rows = []
    with open(file_name, mode) as data_file:
        data_file.seek(0)
        for line in data_file:
            # Skip empty lines to prevent splitting errors
            if line.strip() != "":
                rows.append(line.strip().split(","))
    return rows

## Function 2
def read_catalogue():
    """Loads product names and prices from the catalogue.

    Parameters: None
    Inputs: Product CSV file (when not in demo mode)
    Outputs: None
    Returns: list of products and prices
    """

    if DEMO:
        return [["widget", 4.00], ["gear", 6.00], ["block", 2.50]]
    catalogue = []
    for row in read_rows("products.csv"):
        # Skip the table header row if it contains text instead of prices
        if row[1].strip().lower() != "price":
            catalogue.append([row[0].strip(), float(row[1])])
    return catalogue

## Function 3
def ask_yes_or_no(question):
    """Asks the user a yes or no question.

    Parameters: question (str)
    Inputs: Keyboard input
    Outputs: Prints question prompt
    Returns: bool
    """

    # Convert input to lowercase so both uppercase and lowercase answers work
    answer = input(question + " (y/n): ").strip().lower()
    while answer != "y" and answer != "n":
        answer = input("Enter y or n: ").strip().lower()
    return answer == "y"

## Function 4
def valid_password(password):
    """Checks whether a password meets the required rules.

    Parameters: password (str)
    Inputs: None
    Outputs: None
    Returns: bool
    """

    hasUpper = False
    hasLower = False
    hasDigit = False
    hasSymbol = False
    for char in password:
        if char.isupper():
            hasUpper = True
        elif char.islower():
            hasLower = True
        elif char.isdigit():
            hasDigit = True
        elif char in "!.@#$%^&*()_[]":
            hasSymbol = True
    return len(password) >= 6 and hasUpper and hasLower and hasDigit and hasSymbol

## Function 5
def sign_up():
    """Registers a new user account.

    Parameters: None
    Inputs: User ID and password from keyboard
    Outputs: Prints account creation message
    Returns: None
    """

    existing_ids = []
    for row in read_rows(USERS, "a+"):
        existing_ids.append(row[0])

    userid = input("Choose a user ID: ").strip()
    # Prevent empty IDs, commas (which breaks CSV formatting), or duplicate IDs
    while userid == "" or "," in userid or userid in existing_ids:
        userid = input("That ID can't be used, pick another: ").strip()

    password = input("Choose a password: ")
    while not valid_password(password):
        print("Password needs 6+ characters, an uppercase, a lowercase, a digit")
        print("and one of !.@#$%^&*()_[]")
        password = input("Choose a password: ")

    # Hash the password securely using bcrypt before writing to file
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    with open(USERS, "a") as users_file:
        users_file.write(userid + "," + hashed.decode("utf-8") + "\n")
    print("Account created.")

## Function 6
def authenticate():
    """Logs in a user or creates an account.

    Parameters: None
    Inputs: User ID and password from keyboard
    Outputs: Prints login messages
    Returns: str (user ID)
    """

    if not ask_yes_or_no("Do you have an account?"):
        sign_up()

    accounts = read_rows(USERS, "a+")
    while True:
        userid = input("User ID: ").strip()
        password = input("Password: ").encode("utf-8")
        for row in accounts:
            # Check user ID match and verify password against the stored bcrypt hash
            if row[0] == userid and bcrypt.checkpw(password, row[1].encode("utf-8")):
                print("Signed in as", userid)
                return userid
        print("Wrong user ID or password.")

## Function 7
def read_scan():
    """Gets product input from the user or scanner.

    Parameters: None
    Inputs: Keyboard input or barcode scan
    Outputs: Prints entry prompt
    Returns: str (product information)
    """

    if DEMO:
        return input("Enter products: ")
    method = input("Scan (s) or type (m) the order: ").strip().lower()
    while method != "s" and method != "m":
        method = input("Enter s or m: ").strip().lower()
    if method == "m":
        return input("Enter products: ")
    return scan_barcode()

## Function 8
def lookup_products(products):
    """Finds matching products in the catalogue.

    Parameters: products (str)
    Inputs: None
    Outputs: Prints warning if items are missing
    Returns: list of matching products and prices
    """

    catalogue = read_catalogue()

    # Support both comma-separated and space-separated inputs
    if "," in products:
        entries = products.split(",")
    else:
        entries = products.split()

    matches = []
    for entry in entries:
        name = entry.strip().lower()
        if name == "":
            continue
        found = False
        for item in catalogue:
            if item[0].lower() == name:
                matches.append([item[0], item[1]])
                found = True
                break
        if not found:
            print(entry.strip(), "is not in the catalogue, skipping")
    return matches

## Function 9
def can_pack(product_list):
    """Checks if items are ready to be packed.

    Parameters: product_list (list)
    Inputs: None
    Outputs: Prints warning if setup is incomplete
    Returns: bool
    """

    if len(product_list) == 0:
        print("No valid products in this order.")
        return False
    if DEMO:
        return True
    # Ensure hardware coordinate configuration is fully set
    if len(ABOVE_BIN) != 3 or len(IN_BIN) != 3 or CLOSE_DEGREES == 0:
        print("Bin positions or gripper angle not set.")
        return False
    for item in product_list:
        if item[0].lower() not in PICKUPS:
            print("No pickup position for", item[0])
            return False
    return True

## Function 10
def move_to(position):
    """Moves the robotic arm to 3D coordinates.

    Parameters: position (list)
    Inputs: None
    Outputs: None
    Returns: None
    """

    arm.set_arm_position(position)
    # Pause briefly to let the physical arm finish moving
    time.sleep(2)

## Function 11
def pack_products(product_list):
    """Packs items using the robotic arm.

    Parameters: product_list (list)
    Inputs: User confirmation prompts
    Outputs: Prints packing messages
    Returns: None
    """

    valid_names = []
    for item in read_catalogue():
        valid_names.append(item[0].lower())

    i = 0
    while i < len(product_list):
        if product_list[i][0].lower() not in valid_names:
            print(product_list[i][0], "is not in the catalogue, skipping")
            del product_list[i]
        else:
            i += 1

    if not can_pack(product_list):
        product_list.clear()
        return

    packed = []
    i = 0
    while i < len(product_list):
        name = product_list[i][0]
        if DEMO:
            print("Packing", name)
        else:
            # Ask to refill inventory slot if an item is packed more than once
            if name.lower() in packed:
                if not ask_yes_or_no("Refill " + name + " slot. Ready?"):
                    del product_list[i:]
                    break
            above_item = PICKUPS[name.lower()][0]
            at_item = PICKUPS[name.lower()][1]
            # The sponge needs a different opening angle than the other products
            if name.lower() == "sponge":
                open_degrees = SPONGE_OPEN_DEGREES
            else:
                open_degrees = OPEN_DEGREES

            # Move above object and open gripper
            move_to(above_item)
            arm.rotate_gripper(open_degrees)
            time.sleep(2)

            # Lower arm to object and close gripper
            move_to(at_item)
            arm.rotate_gripper(CLOSE_DEGREES)
            time.sleep(2)
            arm.rotate_gripper(CLOSE_DEGREES)

            # Lift item up, move to bin, and release
            move_to(above_item)
            move_to(ABOVE_BIN)
            move_to(IN_BIN)
            arm.rotate_gripper(open_degrees)
            time.sleep(2)
            move_to(ABOVE_BIN)
            time.sleep(2)
            arm.home()
            arm.rotate_gripper(CLOSE_DEGREES)
            time.sleep(2)
            arm.rotate_gripper(CLOSE_DEGREES)
            print("Packed", name)
        packed.append(name.lower())
        i += 1

    # Return arm to home rest position when complete
    if not DEMO:
        arm.home()

## Function 12
def complete_order(userid, product_list):
    """Calculates costs, prints receipt, and saves order.

    Parameters: userid (str), product_list (list)
    Inputs: None
    Outputs: Prints the receipt and order count
    Returns: None
    """

    if len(product_list) == 0:
        return

    subtotal = 0
    names = []
    print("\nMON-51 RECEIPT -", userid)
    print("-" * 36)
    for item in product_list:
        subtotal += item[1]
        names.append(item[0])
        # Format columns: item name left-aligned, price right-aligned
        print("{:<22} ${:>10.2f}".format(item[0], item[1]))

    discount_percent = random.randint(5, 50)
    discount = round(subtotal * discount_percent / 100, 2)
    tax = round((subtotal - discount) * TAX, 2)
    total = round(subtotal - discount + tax, 2)

    print("-" * 36)
    print("{:<22} ${:>10.2f}".format("Subtotal", subtotal))
    print("{:<22} ${:>10.2f}".format("Discount " + str(discount_percent) + "%", -discount))
    print("{:<22} ${:>10.2f}".format("Tax", tax))
    print("{:<22} ${:>10.2f}".format("Total", total))

    # Save order log entry (userid, total cost, items)
    with open(ORDERS, "a") as orders_file:
        orders_file.write(userid + "," + "{:.2f}".format(total) + "," + ",".join(names) + "\n")

    order_count = 0
    for row in read_rows(ORDERS):
        if row[0] == userid:
            order_count += 1
    print("Orders placed so far:", order_count)

## Function 13
def customer_summary(userid):
    """Shows order history and spending for a user.

    Parameters: userid (str)
    Inputs: Saved order information
    Outputs: Prints order count, spending, and product quantities
    Returns: None
    """

    order_count = 0
    total_spent = 0
    quantities = {}
    for row in read_rows(ORDERS, "a+"):
        if row[0] == userid:
            order_count += 1
            total_spent += float(row[1])
            # Product names begin at index 2 in the saved order rows
            for name in row[2:]:
                if name in quantities:
                    quantities[name] += 1
                else:
                    quantities[name] = 1

    print("\nMON-51 SUMMARY -", userid)
    print("Orders:", order_count)
    print("Total spent: ${:.2f}".format(total_spent))
    print("-" * 36)
    print("{:<22} {:>12}".format("Product", "Quantity"))
    for name in quantities:
        print("{:<22} {:>12}".format(name, quantities[name]))

## Function 14
def main():
    """Runs the main warehouse program loop.

    Parameters: None
    Inputs: User account and order information
    Outputs: Prints welcome and final summary
    Returns: None
    """

    print("Welcome to the Mon-51 warehouse.")
    userid = authenticate()
    another_order = True
    while another_order:
        product_list = lookup_products(read_scan())
        pack_products(product_list)
        complete_order(userid, product_list)
        another_order = ask_yes_or_no("Place another order?")
    customer_summary(userid)
    if not DEMO:
        arm.end_arm_connection()

arm.rotate_gripper(-100)
if __name__ == "__main__":
    main()

