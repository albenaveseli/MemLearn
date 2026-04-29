# Instalo bibliotekan nese nuk e ke
# pip install fpdf2

from fpdf import FPDF

pdf = FPDF()
pdf.add_page()
pdf.set_font("Helvetica", size=16)

pdf.cell(0, 10, "Introduction to Machine Learning", ln=True, align="C")
pdf.ln(5)

pdf.set_font("Helvetica", size=12)

content = [
    ("What is Machine Learning?",
     "Machine Learning (ML) is a branch of artificial intelligence that enables "
     "computers to learn from data without being explicitly programmed. "
     "Instead of following fixed rules, ML systems identify patterns in data "
     "and improve their performance over time through experience."),

    ("Types of Machine Learning",
     "There are three main types: Supervised Learning uses labeled data to train "
     "models to predict outputs. Unsupervised Learning finds hidden patterns in "
     "unlabeled data. Reinforcement Learning trains agents through rewards and "
     "penalties to make decisions in an environment."),

    ("Neural Networks",
     "Neural networks are computing systems inspired by biological neural networks "
     "in the brain. They consist of layers of interconnected nodes (neurons) that "
     "process information. Deep Learning uses neural networks with many layers "
     "to solve complex problems like image recognition and natural language processing."),

    ("Supervised Learning Algorithms",
     "Common supervised learning algorithms include: Linear Regression for predicting "
     "continuous values, Logistic Regression for binary classification, Decision Trees "
     "for interpretable models, Random Forest for ensemble learning, and Support Vector "
     "Machines (SVM) for classification with maximum margin separation."),

    ("Model Evaluation",
     "Evaluating ML models requires metrics such as accuracy, precision, recall, "
     "and F1-score for classification tasks. For regression tasks, common metrics "
     "include Mean Squared Error (MSE) and R-squared. Cross-validation helps ensure "
     "the model generalizes well to unseen data and avoids overfitting."),
]

for title, body in content:
    pdf.set_font("Helvetica", style="B", size=13)
    pdf.cell(0, 8, title, ln=True)
    pdf.set_font("Helvetica", size=11)
    pdf.multi_cell(0, 7, body)
    pdf.ln(4)

pdf.output("docs/ml_notes.pdf")
print("PDF created: docs/ml_notes.pdf")