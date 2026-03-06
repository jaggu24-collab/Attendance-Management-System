import mysql.connector 
import ttkbootstrap as ttk
from tkinter import messagebox 
from tkinter import HORIZONTAL, BOTH, StringVar 
from PIL import Image, ImageTk 
import smtplib 
from email.mime.text import MIMEText 
from email.mime.multipart import MIMEMultipart 
import threading 
import hashlib 
 
# Database connection 
mydb = mysql.connector.connect( 
    host="localhost", 
    user="root", 
    password="", 
    database="attendance", 
    buffered=True 
) 
 
# Email Configuration 
EMAIL_HOST = 'smtp.gmail.com' 
EMAIL_PORT = 587 
EMAIL_USER = 'jaggu242005@gmail.com'  # Change this 
EMAIL_PASSWORD = 'zpoq njuu hpdf knoy'  # Change this (use App Password for Gmail) 
SENDER_EMAIL = EMAIL_USER 
 
# List of all subjects 
ALL_SUBJECTS = ['ELECTRONICS', 'COMPUTERSCIENCE', 'PHYSICS', 'STATS', 'MATHS', 'SANSKRIT', 'TELUGU', 'HINDI', 'ENGLISH', 'PROJECT'] 
 
def hash_password(password): 
    """Hash password using SHA-256""" 
    return hashlib.sha256(password.encode()).hexdigest() 
 
def initialize_database(): 
    """Ensure all required columns exist in the database""" 
    try: 
        cursor = mydb.cursor() 
 
 
 
 
 
 
  
         
        # Get all existing columns 
        cursor.execute("SHOW COLUMNS FROM student1") 
        existing_columns = [column[0] for column in cursor.fetchall()] 
         
        # Add any missing subject columns 
        for subject in ALL_SUBJECTS: 
            column_name = f"{subject}_P" 
            if column_name not in existing_columns: 
                try: 
                    cursor.execute(f"ALTER TABLE student1 ADD COLUMN {column_name} INT DEFAULT 0") 
                    print(f"Added column {column_name} to student1 table") 
                except Exception as e: 
                    print(f"Error adding column {column_name}: {e}") 
         
        # Add email column if not exists 
        if 'email' not in existing_columns: 
            try: 
                cursor.execute("ALTER TABLE student1 ADD COLUMN email VARCHAR(100)") 
                print("Added email column to student1 table") 
            except Exception as e: 
                print(f"Error adding email column: {e}") 
         
        mydb.commit() 
        cursor.close() 
         
    except Exception as e: 
        messagebox.showerror("Database Error", f"Failed to initialize database: {e}") 
 
# Initialize database on startup 
initialize_database() 
 
# ==================== EMAIL FUNCTIONS ==================== 
def send_email(to_email, subject, message): 
    """Send email to specified address""" 
    try: 
        msg = MIMEMultipart() 
        msg['From'] = SENDER_EMAIL 
        msg['To'] = to_email 
        msg['Subject'] = subject 
         
        msg.attach(MIMEText(message, 'plain'))      
        with smtplib.SMTP(EMAIL_HOST, EMAIL_PORT) as server: 
            server.starttls() 
            server.login(EMAIL_USER, EMAIL_PASSWORD) 
            server.send_message(msg) 
        return True 
    except Exception as e: 
        print(f"Error sending email: {e}") 
        return False 
 
# ==================== DATABASE FUNCTIONS ==================== 
def add_admin(username, password): 
    cursor = mydb.cursor() 
    cursor.execute('INSERT INTO admins (username, password) VALUES (%s, %s)',  
                  (username, hash_password(password))) 
    mydb.commit() 
    cursor.close() 
 
def add_student(username, password, name, rollno, gender, date_of_admission, 
email=None): 
    cursor = mydb.cursor() 
    # Create base query 
    columns = ['username', 'password', 'name', 'rollno', 'gender', 'date_of_admission'] 
    placeholders = ['%s'] * len(columns) 
    values = [username, hash_password(password), name, rollno, gender, 
date_of_admission] 
     
    if email: 
        columns.append('email') 
        placeholders.append('%s') 
        values.append(email) 
     
    # Add subject columns 
    for subject in ALL_SUBJECTS: 
        columns.append(f"{subject}_P") 
        placeholders.append('0')  # Default to 0 attendance 
     
    query = f"INSERT INTO student1 ({', '.join(columns)}) VALUES ({', '.join(placeholders)})" 
    cursor.execute(query, values) 
    mydb.commit() 
    cursor.close() 
 
def get_admin(username, password): 
 
    cursor = mydb.cursor() 
    cursor.execute('SELECT * FROM admins WHERE username=%s AND password=%s',  
                  (username, hash_password(password))) 
    admin = cursor.fetchone() 
    cursor.close() 
    return admin 
 
def get_student(username, password): 
    cursor = mydb.cursor() 
    cursor.execute('SELECT id FROM student1 WHERE username=%s AND password=%s',  
                  (username, hash_password(password))) 
    student = cursor.fetchone() 
    cursor.close() 
    return student 
 
def get_student_details(student_id): 
    try: 
        cursor = mydb.cursor() 
        cursor.execute('SELECT id, name, rollno, gender, username, date_of_admission, email FROM student1 WHERE id=%s', (student_id,)) 
        details = cursor.fetchone() 
        cursor.close() 
        return details 
    except Exception as e: 
        print("Error fetching student details:", e) 
        return None 
 
def get_student_attendance(student_id): 
    try: 
        cursor = mydb.cursor() 
        # Build dynamic query for all subjects 
        select_parts = [f"IFNULL({subject}_P, 0) as {subject}_P" for subject in 
ALL_SUBJECTS] 
        query = f"SELECT {', '.join(select_parts)} FROM student1 WHERE id=%s" 
        cursor.execute(query, (student_id,)) 
        attendance = cursor.fetchone() 
        cursor.close() 
        return attendance if attendance else tuple([0]*len(ALL_SUBJECTS)) 
    except Exception as e: 
        print(f"Error getting attendance: {e}") 
        return tuple([0]*len(ALL_SUBJECTS)) 
 
def get_all_students(): 
 
 
 
 
 
 
  
    cursor = mydb.cursor() 
    cursor.execute('SELECT id, name, rollno FROM student1') 
    students = cursor.fetchall() 
    cursor.close() 
    return students 
 
def update_student_details(student_id, username, name, rollno, gender, 
date_of_admission): 
    try: 
        cursor = mydb.cursor() 
        cursor.execute(''' 
            UPDATE student1  
            SET username=%s, name=%s, rollno=%s, gender=%s, date_of_admission=%s 
            WHERE id=%s 
        ''', (username, name, rollno, gender, date_of_admission, student_id)) 
        mydb.commit() 
        cursor.close() 
        return True 
    except Exception as e: 
        print(f"Error updating student details: {e}") 
        return False 
 
def delete_student(student_id): 
    try: 
        cursor = mydb.cursor() 
        cursor.execute('DELETE FROM student1 WHERE id=%s', (student_id,)) 
        mydb.commit() 
        cursor.close() 
        return True 
    except Exception as e: 
        print(f"Error deleting student: {e}") 
        return False 
 
# ==================== HELPER FUNCTIONS ==================== 
def add_admin_and_close(window, username, password): 
    add_admin(username, password) 
    window.destroy() 
    messagebox.showinfo("Success", "Admin registered successfully!") 
 
def add_student_and_close(window, username, password, name, rollno, gender, 
date_of_admission, email=None): 
    add_student(username, password, name, rollno, gender, date_of_admission, email) 
    window.destroy() 
    messagebox.showinfo("Success", "Student registered successfully!") 
 
 
 
 
 
 
  
     
    # Send welcome email if email provided 
    if email: 
        subject = "Welcome to Attendance System" 
        message = f"Hello {name},\n\n" 
        message += "Your account has been successfully created.\n" 
        message += f"Username: {username}\n" 
        message += "Please login to check your attendance regularly.\n\n" 
        message += "Best regards,\nAttendance System Team" 
         
        threading.Thread( 
            target=send_email, 
            args=(email, subject, message), 
            daemon=True 
        ).start() 
 
# ==================== VIEW FUNCTIONS ==================== 
def show_timetable(info_frame): 
    for widget in info_frame.winfo_children(): 
        widget.destroy() 
     
    img_path = r"C:/Users/user/Downloads/TimeTable.jpeg" 
    try: 
        image = Image.open(img_path) 
        image = ImageTk.PhotoImage(image) 
        image_label = ttk.Label(info_frame, image=image) 
        image_label.image = image 
        image_label.pack(padx=10, pady=5) 
    except Exception as e: 
        ttk.Label(info_frame, text="Timetable image not found").pack(padx=10, pady=5) 
 
def show_facultytable(info_frame): 
    for widget in info_frame.winfo_children(): 
        widget.destroy() 
     
    img_path = r"C:/Users/user/Downloads/Faculty.jpeg" 
    try: 
        image = Image.open(img_path) 
        image = ImageTk.PhotoImage(image) 
        image_label = ttk.Label(info_frame, image=image) 
        image_label.image = image 
        image_label.pack(padx=10, pady=5) 
    except Exception as e: 
        ttk.Label(info_frame, text="Faculty image not found").pack(padx=10, pady=5) 
 
 
 
 
 
 
  
 
# ==================== ADMIN PAGE FUNCTIONS ==================== 
def show_add_student_frame(frame): 
    for widget in frame.winfo_children(): 
        widget.destroy() 
 
    ttk.Label(frame, text="Add Student").pack(pady=10) 
     
    # Create entry fields 
    ttk.Label(frame, text="Username:").pack() 
    username_entry = ttk.Entry(frame) 
    username_entry.pack() 
     
    ttk.Label(frame, text="Password:").pack() 
    password_entry = ttk.Entry(frame, show="*") 
    password_entry.pack() 
     
    ttk.Label(frame, text="Name:").pack() 
    name_entry = ttk.Entry(frame) 
    name_entry.pack() 
     
    ttk.Label(frame, text="Roll No:").pack() 
    rollno_entry = ttk.Entry(frame) 
    rollno_entry.pack() 
     
    ttk.Label(frame, text="Gender:").pack() 
    gender_entry = ttk.Entry(frame) 
    gender_entry.pack() 
     
    ttk.Label(frame, text="Date of Admission (YYYY-MM-DD):").pack() 
    date_of_admission_entry = ttk.Entry(frame) 
    date_of_admission_entry.pack() 
     
    # Add email field 
    ttk.Label(frame, text="Email:").pack() 
    email_entry = ttk.Entry(frame) 
    email_entry.pack() 
 
    def submit_student(): 
        username = username_entry.get() 
        password = password_entry.get() 
        name = name_entry.get() 
        rollno = rollno_entry.get() 
        gender = gender_entry.get() 
 
 
 
 
 
 
  
        doa = date_of_admission_entry.get() 
        email = email_entry.get() 
 
        if not all([username, password, name, rollno, gender, doa]): 
            messagebox.showerror("Input Error", "Please fill all required fields.") 
            return 
 
        try: 
            add_student(username, password, name, rollno, gender, doa, email) 
            messagebox.showinfo("Success", f"Student {name} added successfully!") 
            # Clear all entries 
            username_entry.delete(0, 'end') 
            password_entry.delete(0, 'end') 
            name_entry.delete(0, 'end') 
            rollno_entry.delete(0, 'end') 
            gender_entry.delete(0, 'end') 
            date_of_admission_entry.delete(0, 'end') 
            email_entry.delete(0, 'end') 
        except Exception as e: 
            messagebox.showerror("Database Error", f"Failed to add student.\n{e}") 
 
    ttk.Button(frame, text="Add Student", command=submit_student).pack(pady=10) 
 
def show_edit_student_frame(frame): 
    for widget in frame.winfo_children(): 
        widget.destroy() 
 
    ttk.Label(frame, text="Edit Student Details").pack(pady=10) 
     
    # Student selection 
    student_var = StringVar() 
    ttk.Label(frame, text="Select Student:").pack() 
     
    try: 
        students = get_all_students() 
        student_dict = {f"{name} (ID: {id})": id for id, name, rollno in students} 
         
        student_dropdown = ttk.Combobox(frame, textvariable=student_var,  
                                      values=list(student_dict.keys())) 
        student_dropdown.pack(pady=5) 
         
        # Frame for student details 
        details_frame = ttk.Frame(frame) 
        details_frame.pack(fill=BOTH, expand=True, pady=10) 
 
 
 
 
 
 
  
         
        def load_student_details(): 
            for widget in details_frame.winfo_children(): 
                widget.destroy() 
             
            selected = student_var.get() 
            if not selected: 
                return 
                 
            student_id = student_dict[selected] 
            details = get_student_details(student_id) 
             
            if not details: 
                ttk.Label(details_frame, text="No student selected").pack() 
                return 
             
            # Create entry fields 
            ttk.Label(details_frame, text="Username:").pack() 
            username_entry = ttk.Entry(details_frame) 
            username_entry.insert(0, details[4]) 
            username_entry.pack() 
             
            ttk.Label(details_frame, text="Name:").pack() 
            name_entry = ttk.Entry(details_frame) 
            name_entry.insert(0, details[1]) 
            name_entry.pack() 
             
            ttk.Label(details_frame, text="Roll No:").pack() 
            rollno_entry = ttk.Entry(details_frame) 
            rollno_entry.insert(0, details[2]) 
            rollno_entry.pack() 
             
            ttk.Label(details_frame, text="Gender:").pack() 
            gender_entry = ttk.Entry(details_frame) 
            gender_entry.insert(0, details[3]) 
            gender_entry.pack() 
             
            ttk.Label(details_frame, text="Date of Admission (YYYY-MM-DD):").pack() 
            doa_entry = ttk.Entry(details_frame) 
            doa_entry.insert(0, str(details[5])) 
            doa_entry.pack() 
             
            def update_student(): 
                if messagebox.askyesno("Confirm", "Are you sure you want to update this student's details?"): 
                    success = update_student_details( 
                        student_id, 
                        username_entry.get(), 
                        name_entry.get(), 
                        rollno_entry.get(), 
                        gender_entry.get(), 
                        doa_entry.get() 
                    ) 
                    if success: 
                        messagebox.showinfo("Success", "Student details updated successfully!") 
                        load_student_details()  # Refresh the display 
                    else: 
                        messagebox.showerror("Error", "Failed to update student details") 
             
            def delete_handler():  # Renamed to avoid conflict 
                if messagebox.askyesno("Confirm Delete", "Are you sure you want to permanently delete this student?"): 
                    success = delete_student(student_id) 
                    if success: 
                        messagebox.showinfo("Success", "Student deleted successfully") 
                        # Refresh the student list 
                        students = get_all_students() 
                        student_dict.clear() 
                        student_dict.update({f"{name} (ID: {id})": id for id, name, rollno in 
students}) 
                        student_dropdown['values'] = list(student_dict.keys()) 
                        student_var.set('') 
                        for widget in details_frame.winfo_children(): 
                            widget.destroy() 
                    else: 
                        messagebox.showerror("Error", "Failed to delete student") 
             
            # Buttons frame 
            buttons_frame = ttk.Frame(details_frame) 
            buttons_frame.pack(pady=10) 
             
            ttk.Button(buttons_frame, text="Update Details", command=update_student,  
                      bootstyle="success").pack(side="left", padx=5) 
            ttk.Button(buttons_frame, text="Delete Student", command=delete_handler,  
                      bootstyle="danger").pack(side="left", padx=5) 
         
        student_dropdown.bind("<<ComboboxSelected>>", lambda e: 
load_student_details()) 
 
 
 
 
 
 
  
         
    except Exception as e: 
        messagebox.showerror("Error", f"Failed to load students: {e}") 
 
def show_update_attendance_frame(frame): 
    for widget in frame.winfo_children(): 
        widget.destroy() 
 
    selected_subject = StringVar() 
 
    ttk.Label(frame, text="Select Subject").pack(pady=10) 
    subject_dropdown = ttk.Combobox(frame, textvariable=selected_subject, 
values=ALL_SUBJECTS) 
    subject_dropdown.pack() 
 
    # Create scrollable canvas for student list 
    canvas = ttk.Canvas(frame) 
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview) 
    scrollable_frame = ttk.Frame(canvas) 
 
    scrollable_frame.bind( 
        "<Configure>", 
        lambda e: canvas.configure( 
            scrollregion=canvas.bbox("all") 
        ) 
    ) 
 
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw") 
    canvas.configure(yscrollcommand=scrollbar.set) 
 
    canvas.pack(side="left", fill="both", expand=True) 
    scrollbar.pack(side="right", fill="y") 
 
    def load_students(): 
        for widget in scrollable_frame.winfo_children(): 
            widget.destroy() 
 
        try: 
            students = get_all_students() 
            attendance_vars = {} 
 
            for student in students: 
                student_id, student_name, rollno = student 
                ttk.Label(scrollable_frame, text=f"{student_name} ({rollno})").pack(anchor="w", padx=5, pady=2) 
                present_var = ttk.IntVar() 
                attendance_vars[student_id] = present_var 
                ttk.Checkbutton(scrollable_frame, text="Present", variable=present_var).pack(anchor="w", padx=20) 
                ttk.Button(scrollable_frame, text="Submit", command=lambda: update_attendance(selected_subject.get(), attendance_vars)).pack(pady=10) 
 
        except Exception as e: 
            messagebox.showerror("Database Error", f"Failed to load students: {e}") 
 
    ttk.Button(frame, text="Load Students", command=load_students).pack(pady=10) 
 
def update_attendance(subject, attendance_vars): 
    try: 
        cursor = mydb.cursor() 
         
        # Verify the column exists 
        cursor.execute(f"SHOW COLUMNS FROM student1 LIKE '{subject}_P'") 
        if not cursor.fetchone(): 
            messagebox.showerror("Error", f"Attendance column {subject}_P does not exist") 
            return 
             
        for student_id, present_var in attendance_vars.items(): 
            if present_var.get() == 1: 
                cursor.execute(f''' 
                    UPDATE student1  
                    SET {subject}_P = IFNULL({subject}_P, 0) + 1  
                    WHERE id = %s 
                ''', (student_id,)) 
            else: 
                cursor.execute(f''' 
                    UPDATE student1  
                    SET {subject}_P = GREATEST(IFNULL({subject}_P, 0) - 1, 0)  
                    WHERE id = %s 
                ''', (student_id,)) 
                 
        mydb.commit() 
        cursor.close() 
        messagebox.showinfo("Success", f"{subject} attendance updated successfully") 
         
    except Exception as e: 
        messagebox.showerror("Database Error", f"Failed to update attendance: {e}") 
 
 
 
 
 
 
  
 
def show_check_attendance_frame(frame): 
    for widget in frame.winfo_children(): 
        widget.destroy() 
 
    ttk.Label(frame, text="Check Attendance").pack(pady=10) 
 
    # Create scrollable canvas for attendance view 
    canvas = ttk.Canvas(frame) 
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview) 
    scrollable_frame = ttk.Frame(canvas) 
 
    scrollable_frame.bind( 
        "<Configure>", 
        lambda e: canvas.configure(scrollregion=canvas.bbox("all")) 
    ) 
 
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw") 
    canvas.configure(yscrollcommand=scrollbar.set) 
 
    canvas.pack(side="left", fill="both", expand=True) 
    scrollbar.pack(side="right", fill="y") 
 
    try: 
        students = get_all_students() 
 
        for student in students: 
            student_id, student_name, rollno = student 
 
            ttk.Label(scrollable_frame, text=f"{student_name} ({rollno})").pack(anchor="w", padx=10, pady=2) 
 
            attendance = get_student_attendance(student_id) 
            total_classes = 50 * len(ALL_SUBJECTS) 
            total_attended = sum(attendance) 
            percent = (total_attended / total_classes) * 100 if total_classes > 0 else 0 
 
            for i, subject in enumerate(ALL_SUBJECTS): 
                ttk.Label(scrollable_frame, text=f"{subject}: {attendance[i]}").pack(anchor="w", padx=20) 
 
            ttk.Label(scrollable_frame, text=f"Total Attendance: {percent:.2f}%").pack(anchor="w", padx=20, pady=(0, 10)) 
 
 
    except Exception as e: 
        messagebox.showerror("Database Error", f"Failed to load attendance: {e}") 
 
def show_send_reminders_frame(frame): 
    for widget in frame.winfo_children(): 
        widget.destroy() 
 
    ttk.Label(frame, text="Send Attendance Reminders").pack(pady=10) 
     
    # Threshold selection 
    threshold_frame = ttk.Frame(frame) 
    threshold_frame.pack(pady=5) 
    ttk.Label(threshold_frame, text="Threshold Percentage:").pack(side="left") 
    threshold_var = ttk.IntVar(value=75)  # Default threshold 
    threshold_spinbox = ttk.Spinbox(threshold_frame, from_=1, to=100, 
textvariable=threshold_var) 
    threshold_spinbox.pack(side="left") 
    ttk.Label(threshold_frame, text="%").pack(side="left") 
 
    # Subject selection 
    subject_var = StringVar() 
    ttk.Label(frame, text="Select Subject (Optional):").pack() 
    subject_dropdown = ttk.Combobox(frame, textvariable=subject_var,  
                                  values=["All Subjects"] + ALL_SUBJECTS) 
    subject_dropdown.set("All Subjects") 
    subject_dropdown.pack(pady=5) 
 
    # Message template 
    ttk.Label(frame, text="Message Template:").pack() 
    message_text = ttk.Text(frame, height=8, width=50) 
    message_text.pack(pady=5) 
     
    # Default message template 
    default_message = """Dear {student_name}, 
 
Your attendance in {subject} is currently {attendance_percent}% (attended 
{attended}/{total} classes),  
which is below the recommended {threshold}% threshold. 
 
Please improve your attendance to avoid consequences. 
 
Best regards, 
Attendance System""" 
    message_text.insert("1.0", default_message) 
 
 
 
 
 
 
  
 
    # Status label 
    status_label = ttk.Label(frame, text="") 
    status_label.pack(pady=5) 
 
    def send_reminders(): 
        threshold = threshold_var.get() 
        selected_subject = subject_var.get() 
        message_template = message_text.get("1.0", "end-1c") 
         
        if not message_template: 
            messagebox.showerror("Error", "Message template cannot be empty") 
            return 
 
        try: 
            cursor = mydb.cursor() 
             
            # Get all students with their attendance 
            if selected_subject == "All Subjects": 
                # Check all subjects 
                query = """ 
                    SELECT id, name, email,  
                        ELECTRONICS_P, COMPUTERSCIENCE_P, PHYSICS_P, STATS_P, MATHS_P, SANSKRIT_P, TELUGU_P, HINDI_P, ENGLISH_P, PROJECT_P 
                    FROM student1 
                    WHERE email IS NOT NULL 
                """ 
                cursor.execute(query) 
                students = cursor.fetchall() 
                 
                students_to_notify = [] 
                for student in students: 
                    student_id, name, email, *attendance = student 
                    total_possible = 50 * len(ALL_SUBJECTS) 
                    total_attended = sum(attendance) 
                    percent = (total_attended / total_possible) * 100 
                     
                    if percent < threshold: 
                        students_to_notify.append({ 
                            'id': student_id, 
                            'name': name, 
                            'email': email, 
                            'subject': "all subjects", 
                            'attended': total_attended, 
                            'total': total_possible, 
 
 
 
 
 
 
  
                            'percent': percent 
                        }) 
            else: 
                # Check specific subject 
                column_name = f"{selected_subject}_P" 
                query = f""" 
                    SELECT id, name, email, {column_name} 
                    FROM student1 
                    WHERE email IS NOT NULL 
                """ 
                cursor.execute(query) 
                students = cursor.fetchall() 
                 
                students_to_notify = [] 
                for student in students: 
                    student_id, name, email, attended = student 
                    total = 50  # Assuming 50 classes per subject 
                    percent = (attended / total) * 100 
                     
                    if percent < threshold: 
                        students_to_notify.append({ 
                            'id': student_id, 
                            'name': name, 
                            'email': email, 
                            'subject': selected_subject, 
                            'attended': attended, 
                            'total': total, 
                            'percent': percent 
                        }) 
             
            if not students_to_notify: 
                status_label.config(text="No students found below the threshold") 
                return 
             
            # Send emails in background thread 
            def send_emails_thread(): 
                success_count = 0 
                for student in students_to_notify: 
                    # Format the message 
                    message = message_template.format( 
                        student_name=student['name'], 
                        subject=student['subject'], 
                        attended=student['attended'], 
                        total=student['total'], 
 
 
 
 
 
 
  
                        attendance_percent=round(student['percent'], 1), 
                        threshold=threshold 
                    ) 
                     
                    subject_line = f"Attendance Warning ({student['subject']})" 
                     
                    if send_email(student['email'], subject_line, message): 
                        success_count += 1 
                 
                # Update status in main thread 
                frame.after(0, lambda: status_label.config( 
                    text=f"Sent {success_count}/{len(students_to_notify)} reminders successfully" 
                )) 
             
            status_label.config(text="Sending reminders...") 
            threading.Thread(target=send_emails_thread, daemon=True).start() 
             
        except Exception as e: 
            messagebox.showerror("Error", f"Failed to send reminders: {e}") 
        finally: 
            cursor.close() 
 
    ttk.Button(frame, text="Send Reminders", command=send_reminders).pack(pady=10) 
 
def admin_page(master): 
    master.title("Admin Page") 
    master.geometry("800x600") 
 
    paned_window = ttk.Panedwindow(master, orient=HORIZONTAL) 
    paned_window.pack(fill=BOTH, expand=True) 
     
    left_frame = ttk.Frame(paned_window) 
    right_frame = ttk.Frame(paned_window) 
     
    paned_window.add(left_frame, weight=1) 
    paned_window.add(right_frame, weight=3) 
     
    # Navigation buttons 
    add_student_button = ttk.Button(left_frame, text="Add Student",  
                                  command=lambda: show_add_student_frame(right_frame),  
                                  bootstyle="primary") 
    add_student_button.pack(fill=BOTH, padx=10, pady=10)    
 
    edit_student_button = ttk.Button(left_frame, text="Edit/Delete Student",  
                                   command=lambda: show_edit_student_frame(right_frame),  
                                   bootstyle="primary") 
    edit_student_button.pack(fill=BOTH, padx=10, pady=10) 
     
    update_attendance_button = ttk.Button(left_frame, text="Update Attendance",  
                                        command=lambda: 
show_update_attendance_frame(right_frame),  
                                        bootstyle="primary") 
    update_attendance_button.pack(fill=BOTH, padx=10, pady=10) 
     
    check_attendance_button = ttk.Button(left_frame, text="Check Attendance",  
                                       command=lambda: show_check_attendance_frame(right_frame),  
                                       bootstyle="primary") 
    check_attendance_button.pack(fill=BOTH, padx=10, pady=10) 
     
    reminders_button = ttk.Button(left_frame, text="Send Reminders",  
                                command=lambda: show_send_reminders_frame(right_frame),  
                                bootstyle="warning") 
    reminders_button.pack(fill=BOTH, padx=10, pady=10) 
     
    # Show add student frame by default 
    show_add_student_frame(right_frame) 
 
# ==================== STUDENT PAGE FUNCTIONS ==================== 
def student_page(master, student_id): 
    master.title("Student Page") 
    master.geometry("800x600") 
 
    button_frame = ttk.Frame(master) 
    button_frame.pack(side="left", fill="y") 
 
    info_frame = ttk.Frame(master) 
    info_frame.pack(side="right", fill="both", expand=True) 
 
    def check_and_notify_low_attendance(): 
        """Check attendance and send email notification if below threshold""" 
        details = get_student_details(student_id) 
        if not details or not details[6]:  # Check if email exists (index 6 is email) 
            return 
             
        attendance = get_student_attendance(student_id) 
        warning_subjects = [] 
 
 
 
 
 
 
  
         
        for i, subject in enumerate(ALL_SUBJECTS): 
            if attendance[i] < 35:  # Threshold (35/50 classes = 70%) 
                warning_subjects.append(subject) 
         
        if warning_subjects: 
            subject_line = "Attendance Warning Notification" 
            message = f"Dear {details[1]},\n\n" 
            message += "Your attendance is below 70% in these subjects:\n" 
            message += "\n".join(f"- {subj}" for subj in warning_subjects) 
            message += "\n\nPlease improve your attendance to avoid consequences." 
             
            # Send in background thread to avoid UI freeze 
            threading.Thread( 
                target=send_email, 
                args=(details[6], subject_line, message), 
                daemon=True 
            ).start() 
 
    def show_student_details(): 
        for widget in info_frame.winfo_children(): 
            widget.destroy() 
         
        details = get_student_details(student_id) 
        if details: 
            ttk.Label(info_frame, text="Name: " + details[1]).pack(anchor="w", padx=10, 
pady=5) 
            ttk.Label(info_frame, text="Roll No: " + details[2]).pack(anchor="w", padx=10, 
pady=5) 
            ttk.Label(info_frame, text="Gender: " + details[3]).pack(anchor="w", padx=10, 
pady=5) 
            ttk.Label(info_frame, text="Username: " + details[4]).pack(anchor="w", padx=10, 
pady=5) 
            ttk.Label(info_frame, text="Date of Admission: " + 
str(details[5])).pack(anchor="w", padx=10, pady=5) 
            if details[6]:  # Email 
                ttk.Label(info_frame, text="Email: " + details[6]).pack(anchor="w", padx=10, 
pady=5) 
        else: 
            ttk.Label(info_frame, text="No student details found.").pack(anchor="w", 
padx=10, pady=5) 
 
    def show_attendance(): 
        for widget in info_frame.winfo_children(): 
 
 
 
 
 
 
 
            widget.destroy() 
 
        attendance = get_student_attendance(student_id) 
        total_classes = 50 * len(ALL_SUBJECTS) 
         
        # Create a table-like display 
        header = ttk.Frame(info_frame) 
        header.pack(fill="x", padx=10, pady=5) 
        ttk.Label(header, text="Subject", width=15, anchor="w").pack(side="left") 
        ttk.Label(header, text="Attended", width=10, anchor="center").pack(side="left") 
        ttk.Label(header, text="Percentage", width=15, anchor="center").pack(side="left") 
         
        for i, subject in enumerate(ALL_SUBJECTS): 
            row = ttk.Frame(info_frame) 
            row.pack(fill="x", padx=10, pady=2) 
            ttk.Label(row, text=subject, width=15, anchor="w").pack(side="left") 
            ttk.Label(row, text=f"{attendance[i]}/50", width=10, 
anchor="center").pack(side="left") 
            percent = (attendance[i]/50)*100 if attendance[i] else 0 
            ttk.Label(row, text=f"{percent:.1f}%", width=15, 
anchor="center").pack(side="left") 
         
        total_attended = sum(attendance) 
        total_percent = (total_attended/total_classes)*100 
         
        footer = ttk.Frame(info_frame) 
        footer.pack(fill="x", padx=10, pady=10) 
        ttk.Label(footer, text="TOTAL", width=15, anchor="w").pack(side="left") 
        ttk.Label(footer, text=f"{total_attended}/{total_classes}", width=10, 
anchor="center").pack(side="left") 
        ttk.Label(footer, text=f"{total_percent:.1f}%", width=15, 
anchor="center").pack(side="left") 
         
        # Check and notify about low attendance 
        check_and_notify_low_attendance() 
 
    # Buttons 
    ttk.Button(button_frame, text="View Details", command=show_student_details, 
bootstyle="primary").pack(fill="x", padx=10, pady=10) 
    ttk.Button(button_frame, text="View Attendance", command=show_attendance, 
bootstyle="primary").pack(fill="x", padx=10, pady=10) 
    ttk.Button(button_frame, text="View Timetable", command=lambda: 
show_timetable(info_frame), bootstyle="info").pack(fill="x", padx=10, pady=10) 
    ttk.Button(button_frame, text="View Faculty", command=lambda: 
 
 
 
 
 
 
 
show_facultytable(info_frame), bootstyle="info").pack(fill="x", padx=10, pady=10) 
     
    show_student_details() 
 
# ==================== REGISTRATION FORMS ==================== 
def admin_registration_form(master, username, password): 
    admin_registration_window = ttk.Toplevel(master) 
    admin_registration_window.title("Admin Registration") 
    admin_registration_window.geometry("400x300") 
 
    ttk.Label(admin_registration_window, text="Admin Registration Form").pack(pady=10) 
     
    username_label = ttk.Label(admin_registration_window, text="Username:") 
    username_label.pack() 
    username_entry = ttk.Entry(admin_registration_window) 
    username_entry.pack() 
     
    password_label = ttk.Label(admin_registration_window, text="Password:") 
    password_label.pack() 
    password_entry = ttk.Entry(admin_registration_window, show="*") 
    password_entry.pack() 
     
    ttk.Button(admin_registration_window, text="Register",  
              command=lambda: add_admin_and_close(admin_registration_window, 
username_entry.get(), password_entry.get())).pack(pady=10) 
 
def student_registration_form(master, username, password): 
    student_registration_window = ttk.Toplevel(master) 
    student_registration_window.title("Student Registration") 
    student_registration_window.geometry("400x450")  # Increased height for email field 
 
    ttk.Label(student_registration_window, text="Student Registration Form").pack(pady=10) 
     
    username_label = ttk.Label(student_registration_window, text="Username:") 
    username_label.pack() 
    username_entry = ttk.Entry(student_registration_window) 
    username_entry.pack() 
     
    password_label = ttk.Label(student_registration_window, text="Password:") 
    password_label.pack() 
    password_entry = ttk.Entry(student_registration_window, show="*") 
    password_entry.pack() 
   
    name_label = ttk.Label(student_registration_window, text="Name:") 
    name_label.pack() 
    name_entry = ttk.Entry(student_registration_window) 
    name_entry.pack() 
     
    rollno_label = ttk.Label(student_registration_window, text="Roll No:") 
    rollno_label.pack() 
    rollno_entry = ttk.Entry(student_registration_window) 
    rollno_entry.pack() 
     
    gender_label = ttk.Label(student_registration_window, text="Gender:") 
    gender_label.pack() 
    gender_entry = ttk.Entry(student_registration_window) 
    gender_entry.pack() 
     
    date_of_admission_label = ttk.Label(student_registration_window, text="Date of Admission (YYYY-MM-DD):") 
    date_of_admission_label.pack() 
    date_of_admission_entry = ttk.Entry(student_registration_window) 
    date_of_admission_entry.pack() 
     
    # Add email field 
    email_label = ttk.Label(student_registration_window, text="Email:") 
    email_label.pack() 
    email_entry = ttk.Entry(student_registration_window) 
    email_entry.pack() 
     
    ttk.Button(student_registration_window, text="Register",  
              command=lambda: add_student_and_close( 
                  student_registration_window,  
                  username_entry.get(),  
                  password_entry.get(), 
                  name_entry.get(),  
                  rollno_entry.get(),  
                  gender_entry.get(), 
                  date_of_admission_entry.get(), 
                  email_entry.get()  # Include email 
              )).pack(pady=10) 
 
# ==================== LOGIN FUNCTION ==================== 
def login(master, username_entry, password_entry): 
    username = username_entry.get() 
    password = password_entry.get()  
    admin = get_admin(username, password) 
    if admin: 
        master.withdraw() 
        admin_window = ttk.Toplevel(master) 
        admin_page(admin_window) 
        return 
     
    student = get_student(username, password) 
    if student: 
        master.withdraw() 
        student_window = ttk.Toplevel(master) 
        student_page(student_window, student[0]) 
        return 
     
    messagebox.showerror("Error", "Invalid username or password") 
 
# ==================== MAIN APPLICATION ==================== 
def main(): 
    root = ttk.Window(themename="darkly") 
    root.title("Login") 
    root.geometry("800x600") 
 
    username_label = ttk.Label(root, text="Username:") 
    username_label.pack(pady=5) 
    username_entry = ttk.Entry(root) 
    username_entry.pack(pady=5) 
 
    password_label = ttk.Label(root, text="Password:") 
    password_label.pack(pady=5) 
    password_entry = ttk.Entry(root, show="*") 
    password_entry.pack(pady=5) 
 
    login_button = ttk.Button(root, text="Login",  
                            command=lambda: login(root, username_entry, password_entry),  
                            bootstyle="primary") 
    login_button.pack(pady=10) 
 
    admin_register_button = ttk.Button(root, text="Register as Admin",  
                                     command=lambda: admin_registration_form(root, 
username_entry.get(), password_entry.get()),  
                                     bootstyle="success") 
    admin_register_button.pack(pady=5) 
 
 
 
 
 
 
 
  
    student_register_button = ttk.Button(root, text="Register as Student",  
                                       command=lambda: student_registration_form(root, 
username_entry.get(), password_entry.get()),  
                                       bootstyle="info") 
    student_register_button.pack(pady=5) 
 
    root.mainloop() 
 
if __name__ == "__main__": 
    main()
