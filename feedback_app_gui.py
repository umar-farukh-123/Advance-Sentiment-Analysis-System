import tkinter as tk
from tkinter import messagebox, ttk, scrolledtext
from feedback_backend import (
    summarize_text, analyze_sentiment, extract_keywords,
    store_feedback, view_all_feedbacks, teacher_summary,
    teacher_performance_graph, compare_teachers_subject
)
from nltk.tokenize import word_tokenize

def add_feedback():
    try:
        student_name = name_entry.get()
        student_id = id_entry.get()
        semester = semester_entry.get()
        department = dept_entry.get()
        teacher_name = teacher_entry.get()
        subject = subject_entry.get()
        year = int(year_entry.get())
        review = review_text.get("1.0", tk.END).strip()

        if not all([student_name, student_id, teacher_name, subject, review]):
            messagebox.showwarning("Input Error", "Please fill in all required fields.")
            return

        summary = summarize_text(review)
        sentiment, score = analyze_sentiment(review)
        keywords = extract_keywords(review)
        word_count = len(word_tokenize(review))

        store_feedback((
            student_name, student_id, semester, department,
            teacher_name, subject, review, summary, sentiment,
            score, keywords, word_count, year
        ))

        result_text.set(f"""
        ✅ Feedback Saved!
        Summary: {summary}
        Sentiment: {sentiment} (Score: {score})
        Keywords: {keywords}
        Word Count: {word_count}
        """)

    except Exception as e:
        messagebox.showerror("Error", str(e))


def view_feedbacks():
    win = tk.Toplevel(root)
    win.title("All Feedbacks")
    win.geometry("900x500")
    text = tk.Text(win, wrap=tk.WORD)
    text.pack(fill=tk.BOTH, expand=True)

    import io
    import sys
    buffer = io.StringIO()
    sys.stdout = buffer
    view_all_feedbacks()
    sys.stdout = sys.__stdout__
    output = buffer.getvalue()
    text.insert(tk.END, output)
    buffer.close()


def view_teacher_summary():
    win = tk.Toplevel(root)
    win.title("Teacher Summary")
    win.geometry("700x400")
    text = tk.Text(win, wrap=tk.WORD)
    text.pack(fill=tk.BOTH, expand=True)

    import io
    import sys
    buffer = io.StringIO()
    sys.stdout = buffer
    teacher_summary()
    sys.stdout = sys.__stdout__
    output = buffer.getvalue()
    text.insert(tk.END, output)
    buffer.close()


def show_performance_graph():
    teacher_performance_graph()


def compare_subjects():
    compare_teachers_subject()


# ---------------- GUI Layout ----------------

root = tk.Tk()
root.title("Student Feedback Analyzer")
root.geometry("700x700")
root.configure(bg="#f0f4f7")

tk.Label(root, text="📋 Student Feedback Form", font=("Arial", 18, "bold"), bg="#f0f4f7").pack(pady=10)

frame = tk.Frame(root, bg="#f0f4f7")
frame.pack(pady=10)

labels = ["Student Name", "Student ID", "Semester", "Department", "Teacher Name", "Subject", "Year"]
entries = []
for i, label in enumerate(labels):
    tk.Label(frame, text=label, bg="#f0f4f7", font=("Arial", 10)).grid(row=i, column=0, sticky="w", pady=3)
    e = tk.Entry(frame, width=40)
    e.grid(row=i, column=1, pady=3)
    entries.append(e)

(name_entry, id_entry, semester_entry, dept_entry, teacher_entry, subject_entry, year_entry) = entries

tk.Label(root, text="Feedback Text:", bg="#f0f4f7", font=("Arial", 10)).pack(anchor="w", padx=30)
review_text = scrolledtext.ScrolledText(root, width=70, height=10)
review_text.pack(pady=5)

result_text = tk.StringVar()
tk.Label(root, textvariable=result_text, bg="#f0f4f7", fg="green", wraplength=600, justify="left").pack(pady=10)

btn_frame = tk.Frame(root, bg="#f0f4f7")
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Submit Feedback", command=add_feedback, bg="#4caf50", fg="white", width=20).grid(row=0, column=0, padx=10)
tk.Button(btn_frame, text="View All Feedbacks", command=view_feedbacks, bg="#2196f3", fg="white", width=20).grid(row=0, column=1, padx=10)
tk.Button(btn_frame, text="Teacher Summary", command=view_teacher_summary, bg="#ff9800", fg="white", width=20).grid(row=1, column=0, pady=10)
tk.Button(btn_frame, text="Performance Graph", command=show_performance_graph, bg="#9c27b0", fg="white", width=20).grid(row=1, column=1, pady=10)
tk.Button(btn_frame, text="Compare by Subject", command=compare_subjects, bg="#795548", fg="white", width=20).grid(row=2, column=0, pady=10)
tk.Button(btn_frame, text="Exit", command=root.destroy, bg="#f44336", fg="white", width=20).grid(row=2, column=1, pady=10)

root.mainloop()
