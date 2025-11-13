from textblob import TextBlob
from sklearn.feature_extraction.text import TfidfVectorizer
import mysql.connector
import nltk

from nltk.tokenize import sent_tokenize, word_tokenize
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

nltk.download('punkt_tab', quiet=True)


def get_connection():
    conn=mysql.connector.connect(
        host="localhost",
        user="root",
        password="Pocox264%",
        database="studentdb",
        port=3306
    )
    return conn

def summarize_text(text,max_words=50):
    
    sentences=sent_tokenize(text)
    
    if len(sentences)==1:
        return " ".join(word_tokenize(text)[:max_words])
    
    vectorizer=TfidfVectorizer(stop_words='english')
    X=vectorizer.fit_transform(sentences)
    
    scores=np.asarray(X.sum(axis=1)).ravel()
    top_indices=scores.argsort()[-2:][::-1]
    top_sentences=[sentences[i] for i in top_indices]
    summary=" ".join(top_sentences)
    words=word_tokenize(summary)
    
    if len(words)>max_words:
        summary=" ".join(words[:max_words])+"..."
        
    return summary



def analyze_sentiment(text):
    blob=TextBlob(text)
    polarity=blob.sentiment.polarity
    
    if polarity>0.2:
        sentiment="POSITIVE"
        
    elif polarity<-0.2:
        sentiment="NEGATIVE"
    else:
        sentiment="NEUTRAL"
        
    return sentiment, round(polarity, 3)


def extract_keywords(text,top_n=3):
    vectorizer=TfidfVectorizer(stop_words='english')
    X=vectorizer.fit_transform([text])
    indices=np.argsort(np.asarray(X.sum(axis=0)).ravel())[::-1]
    features=vectorizer.get_feature_names_out()
    top_keywords=[features[i] for i in indices[:top_n]]
    
    return ", ".join(top_keywords)



def get_user_input():
    print("=== Enter Student Feedback ===")
    student_name=input("Student Name: ")
    student_id=input("Student ID: ")
    semester=input("Semester: ")
    department=input("Department: ")
    teacher_name=input("Teacher Name: ")
    subject=input("Subject: ")
    year=int(input("Year (e.g., 2024): "))
    review=input("Write Feedback: ")
    
    return student_name, student_id, semester, department, teacher_name, subject, review, year



def store_feedback(data):
    try:
        connection=get_connection()
        cursor=connection.cursor()
        query= """
            INSERT INTO student_feedback (
                student_name, student_id, semester, department,
                teacher_name, subject, review, short_review,
                sentiment, sentiment_score, keywords, word_count, year
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, data)
        connection.commit()
        cursor.close()
        connection.close()
        print("\nFeedback successfully saved to MySQL database.")
        
    except Exception as e:
        print("Database Error:", e)



def view_all_feedbacks():
    try:
        connection=get_connection()
        cursor=connection.cursor()
        cursor.execute("SELECT student_name, teacher_name, subject, short_review, sentiment, keywords, word_count, year FROM student_feedback")
        rows=cursor.fetchall()
        print("\n--- All Feedbacks ---")
        for row in rows:
            print(f"Student: {row[0]},Teacher: {row[1]},Subject: {row[2]}, Summary: {row[3]}, Sentiment: {row[4]}, Keywords: {row[5]}, Words: {row[6]}, Year: {row[7]}")
        cursor.close()
        connection.close()
        
    except Exception as e:
        print("Error:", e)



def teacher_summary():
    try:
        connection=get_connection()
        cursor=connection.cursor()
        query="""
            SELECT teacher_name,
                   COUNT(*) AS total,
                   SUM(CASE WHEN sentiment='POSITIVE' THEN 1 ELSE 0 END) AS positive,
                   SUM(CASE WHEN sentiment='NEGATIVE' THEN 1 ELSE 0 END) AS negative,
                   SUM(CASE WHEN sentiment='NEUTRAL' THEN 1 ELSE 0 END) AS neutral
            FROM student_feedback
            GROUP BY teacher_name
        """
        cursor.execute(query)
        rows=cursor.fetchall()
        print("\n--- Teacher-wise Feedback Summary ---")
        for row in rows:
            print(f"Teacher: {row[0]}, Total: {row[1]}, Positive: {row[2]}, Negative: {row[3]}, Neutral: {row[4]}")
        cursor.close()
        connection.close()
    except Exception as e:
        print("Error:", e)



def teacher_performance_graph():
    try:
        connection=get_connection()
        cursor=connection.cursor(dictionary=True)
        query="""
            SELECT teacher_name, year,
                   AVG(CASE WHEN sentiment='POSITIVE' THEN sentiment_score ELSE 0 END) AS avg_positive,
                   AVG(CASE WHEN sentiment='NEGATIVE' THEN sentiment_score ELSE 0 END) AS avg_negative
            FROM student_feedback
            GROUP BY teacher_name, year
            ORDER BY teacher_name, year;
        """
        cursor.execute(query)
        data=cursor.fetchall()
        cursor.close()
        connection.close()

        if data:
            teachers=[row['teacher_name'] for row in data]
            years=[row['year'] for row in data]
            positives=[row['avg_positive'] for row in data]
            negatives=[row['avg_negative'] for row in data]

            sns.set(style="whitegrid")
            plt.figure(figsize=(10, 6))
            plt.title("Teacher Performance Over Years (Sentiment Score)", fontsize=15)
            plt.xlabel("Year")
            plt.ylabel("Average Sentiment Score")
            plt.xticks(rotation=45)
            plt.grid(True, linestyle='--', alpha=0.6)
            plt.plot(years, positives, marker='o', linestyle='-', label='Positive Sentiment', color='green')
            plt.plot(years, negatives, marker='o', linestyle='-', label='Negative Sentiment', color='red')
            plt.legend()
            plt.tight_layout()
            plt.show()
            
        else:
            print("No data found for performance graph.")
            
    except Exception as e:
        print("Error generating graph:", e)


def compare_teachers_subject():
    subject=input("Enter subject to compare: ")
    
    try:
        connection=get_connection()
        cursor=connection.cursor(dictionary=True)
        query= """
            SELECT teacher_name, year,
                   AVG(CASE WHEN sentiment='POSITIVE' THEN sentiment_score ELSE 0 END) AS avg_positive,
                   AVG(CASE WHEN sentiment='NEGATIVE' THEN sentiment_score ELSE 0 END) AS avg_negative
            FROM student_feedback
            WHERE subject=%s AND year >= YEAR(CURDATE())-5
            GROUP BY teacher_name, year
            ORDER BY teacher_name, year;
        """
        cursor.execute(query,(subject,))
        data=cursor.fetchall()
        cursor.close()
        connection.close()

        if not data:
            print("No data found for this subject.")
            return


        teacher_dict = {}
        for row in data:
            t=row['teacher_name']
            if t not in teacher_dict:
                teacher_dict[t] = {'years': [], 'positive': [], 'negative': []}
            teacher_dict[t]['years'].append(row['year'])
            teacher_dict[t]['positive'].append(row['avg_positive'])
            teacher_dict[t]['negative'].append(row['avg_negative'])

        
        sns.set(style="whitegrid")
        plt.figure(figsize=(12, 6))
        plt.title(f"Teacher Performance Comparison - {subject}", fontsize=15)
        plt.xlabel("Year")
        plt.ylabel("Average Sentiment Score")
        plt.xticks(rotation=45)
        plt.grid(True, linestyle='--', alpha=0.6)

        colors = ['green', 'red', 'blue', 'orange', 'purple', 'brown', 'cyan']
        
        for i, (teacher, values) in enumerate(teacher_dict.items()):
            color = colors[i % len(colors)]
            plt.plot(values['years'],values['positive'],marker='o', linestyle='-',label=f"{teacher} - Positive", color=color)
            plt.plot(values['years'],values['negative'], marker='x',linestyle='--', label=f"{teacher} - Negative",color=color)

        plt.legend()
        plt.tight_layout()
        plt.show()

    except Exception as e:
        print("Error:", e)



def main():
    while True:
        print("\n1.Add Feedback\n2.View All Feedbacks\n3.Teacher Summary\n4.View Teacher Performance Graph\n7.Compare-Teachers based on particular subject\n6.Exit")
        
        choice=input("Choose option: ")

        if choice=='1':
            
            student_name, student_id, semester, department, teacher_name, subject, review, year = get_user_input()
            summary=summarize_text(review)
            sentiment, score=analyze_sentiment(review)
            keywords=extract_keywords(review)
            word_count=len(word_tokenize(review))

            print(f"\nShort Summary: {summary}")
            print(f"Sentiment: {sentiment} (Score: {score})")
            print(f"Keywords: {keywords}")
            print(f"Word Count: {word_count}")

            store_feedback((
                student_name, student_id, semester, department,
                teacher_name, subject, review, summary, sentiment,
                score, keywords, word_count, year
            ))

        elif choice=='2':
            view_all_feedbacks()

        elif choice=='3':
            teacher_summary()

        elif choice=='4':
            teacher_performance_graph()

        elif choice=='5':
            print("Exiting program...")
            break
        elif choice=='5':
            compare_teachers_subject()

        elif choice=='6':
            print("Exiting program...")
            break
        else:
            print("Invalid option. Try again.")


if __name__ == "__main__":
    main()
