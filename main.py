import pandas as pd
from datetime import date
from tkinter import *
from tkinter import filedialog, messagebox
import threading
import time

# setting up global variables
filepath = ''
win = Tk()
running = True
button_pressed = BooleanVar()


def background_task():
    while running:
        time.sleep(1)


def on_closing():
    global button_pressed
    global running
    running = False
    button_pressed.set(True)


# This method opens a window of file explorer
# It then sets the global variable filepath to the file it grabs
def get_filepath(csv, threadbare):
    global filepath
    filepath = None
    if csv:
        filepath = filedialog.askopenfilename(filetypes=[('CSV Files', '*.csv')])
    else:
        filepath = filedialog.askdirectory()
    if not filepath:
        on_closing()
        threadbare.join()
    win.quit()


def move_window(position):
    global win
    win.geometry(position)
    win.update()


# This sets up the window
def file_explorer_setup():
    global win
    win.geometry("750x500+100+200")
    for n in range(0, 3):
        win.grid_columnconfigure(n, weight=1)


# This adds lines of text to the window
def add_label(info_text, layer, col=1, span=False, span_num=2):
    global win
    label = Label(win, text=info_text, font='Georgia 12', justify='left')
    if span:
        label.grid(row=layer, column=col, pady=10, sticky='nsew', columnspan=span_num)
    else:
        label.grid(row=layer, column=col, pady=10, sticky='nsew')
    win.update()
    return label


if __name__ == '__main__':
    win.protocol("WM_DELETE_WINDOW", on_closing)
    thread = threading.Thread(target=background_task)
    thread.start()

    file_explorer_setup()

    add_label("Select the csv file to be cleaned with the button", layer=0, col=1)
    file_button = Button(win, text="Get CSV File", command=lambda: (get_filepath(True, thread), button_pressed.set(True)))
    file_button.grid(row=1, column=1, pady=10, padx=50)

    win.wait_variable(button_pressed)
    button_pressed.set(False)
    file_button.config(state='disabled')

    # Obtain the original CSV file
    try:
        original_csv = pd.read_csv(filepath.replace('"', ""), dtype=object)
    except FileNotFoundError:
        exit(0)

    # fix capitals in study status
    study_info = add_label("Reformatting column E", layer=2)
    win.update()
    for i in range(0, len(original_csv)):
        original_csv.iat[i, 4] = str(original_csv.iat[i, 4]).title()
        original_csv.iat[i, 4] = str(original_csv.iat[i, 4]).replace("Not_Yet_Recruiting", "Not yet recruiting")
        original_csv.iat[i, 4] = str(original_csv.iat[i, 4]).replace("Active_Not_Recruiting", "Active, not recruiting")
        original_csv.iat[i, 4] = str(original_csv.iat[i, 4]).replace("Enrolling_By_Invitation", "Enrolling by invitation")

    study_info.config(text="Reformatting column E: Checking")
    win.update()

    # test to make sure everything cleaned up correctly
    for test in original_csv["Study Status"]:
        if "_" in test:
            win.iconify()
            messagebox.showerror("WARNING!", "The program has failed to clean up")
            print("NOTICE!! A NEW STUDY STATUS HAS BEEN ADDED THAT THIS PROGRAM CANNOT CLEAN UP!")
            print("THE STATUS IS: " + test)
            input("Press enter to end the program: ")
            running = False
            thread.join()
            exit(0)
    study_info.config(text="Reformatting column E: Done")
    win.update()

    # Fix the phase text
    phase_info = add_label("Reformatting column Q", layer=3)
    win.update()
    for i in range(0, len(original_csv)):
        if str(original_csv.iat[i, 16]) != 'nan':
            original_csv.iat[i, 16] = original_csv.iat[i, 16].replace("PHASE", "Phase ")
            original_csv.iat[i, 16] = original_csv.iat[i, 16].replace("EARLY_", "Early ")
            win.update()

    phase_info.config(text="Reformatting column Q: Checking")
    win.update()

    # test to make sure everything fixed properly
    for test in original_csv["Phases"]:
        if str(test) != 'nan':
            if "_" in test or not test.istitle():
                win.iconify()
                messagebox.showerror("WARNING!", "The program has failed to clean up")
                print("NOTICE!! A CELL IN COLUMN Q CANNOT BE CLEANED UP!")
                print("THE OFFENDING CELL IS: " + test)
                input("Press enter to end the program: ")
                running = False
                thread.join()
                exit(0)
    phase_info.config(text="Reformatting column Q: Done")
    win.update()

    # fix the date formatting and add a day if one does not exist
    dates_info = add_label("Reformatting columns W-AB", layer=4)
    win.update()
    for c in range(0, 6):
        for i in range(0, len(original_csv)):
            cell = str(original_csv.iat[i, 22 + c]).replace('-', '/')
            if len(cell) > 6:
                if len(cell) == 7:
                    cell += "/01"
                original_csv.iat[i, 22 + c] = cell[5:] + '/' + cell[0:4]
            win.update()

    dates_info.config(text="Reformatting columns W-AB: Checking")
    win.update()

    # test to make sure all the dates were formatted correctly
    for c in range(0, 6):
        for i in range(0, len(original_csv)):
            cell = str(original_csv.iat[i, 22 + c])
            if "-" in cell or len(cell) != 10 and cell != "nan":
                win.iconify()
                messagebox.showerror("WARNING!", "The program has failed to clean up")
                print("A CELL IN COLUMNS W-AB CANNOT BE CLEANED UP!")
                print("THE OFFENDING CELL IS: " + cell)
                input("Press enter to end the program: ")
                running = False
                thread.join()
                exit(0)
            if cell == "nan":
                original_csv.iat[i, 22 + c] = ""
            else:
                if original_csv.iat[i, 22 + c][3] == '0':
                    original_csv.iat[i, 22 + c] = original_csv.iat[i, 22 + c][0:3] + original_csv.iat[i, 22 + c][4:]
                if original_csv.iat[i, 22 + c][0] == '0':
                    original_csv.iat[i, 22 + c] = original_csv.iat[i, 22 + c][1:]
    dates_info.config(text="Reformatting columns W-AB: Done")
    win.update()

    # save copy of cleaned csv for database
    add_label("Select the folder to save the database copy to", layer=5)
    folder_button_1 = Button(win, text="Select folder", command=lambda: (get_filepath(False, thread), button_pressed.set(True)))
    folder_button_1.grid(row=6, column=1, pady=10)

    win.wait_variable(button_pressed)
    button_pressed.set(False)
    folder_button_1.config(state='disabled')

    try:
        original_csv.to_csv(filepath + '\\ctg-studies.csv', index=False)
    except PermissionError:
        exit(0)

    # save copy of cleaned csv for archiving
    add_label("Select the folder to archive to", layer=7)
    folder_button_2 = Button(win, text="Select folder", command=lambda: (get_filepath(False, thread), button_pressed.set(True)))
    folder_button_2.grid(row=8, column=1, pady=10)

    win.wait_variable(button_pressed)
    button_pressed.set(False)
    folder_button_2.config(state='disabled')

    try:
        original_csv.to_csv(filepath.replace('"', "") + '\\' + str(date.today()) + '-ctg-studies-CLEAN.csv', index=False)
    except PermissionError:
        exit(0)

    add_label("This csv file has " + str(len(original_csv)) + " rows", layer=9)
    Button(win, text="Finish", command=lambda: (button_pressed.set(True))).grid(row=10, column=1, pady=10)
    win.wait_variable(button_pressed)
    win.destroy()
    running = False
    thread.join()
