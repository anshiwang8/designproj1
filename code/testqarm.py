#test file for calibrating the q arm
#fill in the coordinates below while testing, then copy them into Mon-51code.py
import time

#calibration values, all positions are [x, y, z]
HOME = [0.42871803996290225, 0.0016445226504916716, 0.4748951552865945]

#index 0-5 matches the order of products.csv (Sponge, Bottle, Rook, D12, Bowl, WitchHat)
#each object has (above location, at location)
PICKUPS = [
    [[0.5901128563819966, 0.13302335474894658, 0.1480821254564461], [0.6017094203210622, 0.13563745444538935, 0.06894563078586766]],  # 0
    [[0.5845061666035093, 0.05803578818311708, 0.14546361620204426], [0, 0, 0]],  # 1
    [[0.608554199549582, -0.0660865232162236, 0.05972840306335628], [0.6140695044860132, -0.07145609264512354, 0.024654778032279334]],  # 2
    [[0, 0, 0], [0, 0, 0]],  # 3
    [[0.6098947528776185, -0.12768225102692726, 0.06381283771363608], [0.6111123599972723, -0.12793715864364355, 0.03222568351968966]], # 4
    [[0, 0, 0], [0, 0, 0]] # 5
    ]

ABOVE_BIN = [0, 0, 0]
IN_BIN = [0, 0, 0]

#gripper angles, same as Mon-51code.py
CLOSE_DEGREES = -50
OPEN_DEGREES = 20

#how long to wait at each spot
MOVE_DELAY = 2
HOLD_DELAY = 3


def moveTo(position):
    arm.set_arm_position(position)
    time.sleep(MOVE_DELAY)


def isSet(position):
    return position != [0, 0, 0]


def testObject(index):
    if index < 0 or index >= len(PICKUPS):
        print("Object index must be 0 to", len(PICKUPS) - 1)
        return

    above = PICKUPS[index][0]
    at = PICKUPS[index][1]
    if not isSet(above) or not isSet(at):
        print("Object", index, "positions are not set yet")
        return

    #same sequence as pack_products in Mon-51code.py
    print("Moving to object", index)
    #go above the object and open the gripper
    moveTo(above)
    arm.rotate_gripper(OPEN_DEGREES)
    time.sleep(MOVE_DELAY)
    #go down to the object and grab it
    moveTo(at)
    arm.rotate_gripper(CLOSE_DEGREES)
    time.sleep(MOVE_DELAY)
    arm.rotate_gripper(CLOSE_DEGREES)
    #lift back up
    moveTo(above)

    if isSet(ABOVE_BIN) and isSet(IN_BIN):
        #go to the bin and drop it in
        print("Dropping object", index, "in the bin")
        moveTo(ABOVE_BIN)
        moveTo(IN_BIN)
        arm.rotate_gripper(OPEN_DEGREES)
        time.sleep(MOVE_DELAY)
        moveTo(ABOVE_BIN)
    else:
        #bin not calibrated yet, put the object back where it was
        print("Bin positions not set - holding for", HOLD_DELAY, "seconds, then putting it back")
        time.sleep(HOLD_DELAY)
        moveTo(at)
        arm.rotate_gripper(OPEN_DEGREES)
        time.sleep(MOVE_DELAY)
        moveTo(above)

    print("Going back")
    moveTo(HOME)


def main():
    moveTo(HOME)
    choice = input("Object to test (0-5), or q to quit: ").strip().lower()
    while choice != "q":
        if choice.isdigit():
            testObject(int(choice))
        else:
            print("Enter a number 0-5 or q")
        choice = input("Object to test (0-5), or q to quit: ").strip().lower()
    arm.end_arm_connection()


main()
