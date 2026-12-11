
import re
import pandas as pd
import gradio as gr
import plotly.express as px

def analyse_sentiment(review):
    if not isinstance(review, str) or not review.strip():
        return "Neutral"

    text = review.lower()

    positive_words = [
        "excellent", "good", "great", "love",
        "helpful", "amazing", "fast", "happy",
        "satisfied", "wonderful", "perfect"
    ]

    negative_words = [
        "bad", "poor", "late", "expensive",
        "damaged", "disappointing", "terrible",
        "slow", "worst", "awful", "broken"
    ]

    negative_phrases = [
        "not good", "not helpful", "not satisfied",
        "not worth", "not working"
    ]

    if any(phrase in text for phrase in negative_phrases):
        return "Negative"

    words = re.findall(r"\b[\w']+\b", text)

    positive_count = sum(w in positive_words for w in words)
    negative_count = sum(w in negative_words for w in words)

    if positive_count > negative_count:
        return "Positive"
    elif negative_count > positive_count:
        return "Negative"

    return "Neutral"


def detect_topic(review):
    if not isinstance(review, str) or not review.strip():
        return "Other"

    text = review.lower()

    topics = {
        "Product Quality": [
            "quality", "product", "packaging",
            "damaged", "broken"
        ],
        "Delivery": [
            "delivery", "late", "shipping",
            "fast", "arrived"
        ],
        "Customer Service": [
            "service", "support", "helpful",
            "staff", "response"
        ],
        "Pricing": [
            "price", "expensive", "cost",
            "cheap", "affordable"
        ]
    }

    scores = {
        topic: sum(word in text for word in keywords)
        for topic, keywords in topics.items()
    }

    best_topic = max(scores, key=scores.get)

    return best_topic if scores[best_topic] > 0 else "Other"


def generate_recommendation(topic, sentiment):

    if sentiment != "Negative":
        return (
            "Maintain service quality and continue "
            "monitoring customer feedback."
        )

    recommendations = {
        "Product Quality":
            "Improve product quality checks and packaging standards.",
        "Delivery":
            "Review delivery operations and improve delivery tracking.",
        "Customer Service":
            "Train customer support staff and improve response time.",
        "Pricing":
            "Review pricing strategy and communicate product value clearly.",
        "Other":
            "Investigate the complaint and identify its root cause."
    }

    return recommendations.get(topic, recommendations["Other"])


def analyse_customer(review):
    return {
        "Customer Review": review,
        "Sentiment": analyse_sentiment(review),
        "Topic": detect_topic(review)
    }


def analyse_business_review(review):
    result = analyse_customer(review)

    recommendation = generate_recommendation(
        result["Topic"],
        result["Sentiment"]
    )

    return {
        "Customer Review": result["Customer Review"],
        "Sentiment": result["Sentiment"],
        "Topic": result["Topic"],
        "Business Recommendation": recommendation
    }


def analyse_multiple_reviews(review_list):

    results = []

    for review in review_list:
        if not isinstance(review, str) or not review.strip():
            continue

        results.append(analyse_business_review(review))

    df = pd.DataFrame(results)

    if df.empty:
        return df, {
            "Total Reviews": 0,
            "Positive": 0,
            "Negative": 0,
            "Neutral": 0
        }

    summary = {
        "Total Reviews": len(df),
        "Positive": int((df["Sentiment"] == "Positive").sum()),
        "Negative": int((df["Sentiment"] == "Negative").sum()),
        "Neutral": int((df["Sentiment"] == "Neutral").sum())
    }

    return df, summary


def detect_complaint(review):

    if not isinstance(review, str) or not review.strip():
        return "No Complaint"

    text = review.lower()

    complaint_categories = {
        "Product Quality Complaint": [
            "poor quality", "bad quality",
            "broken", "defective", "not working"
        ],
        "Delivery Complaint": [
            "late delivery", "delayed delivery",
            "not delivered", "delivery problem"
        ],
        "Packaging Complaint": [
            "damaged packaging", "broken packaging",
            "poor packaging", "packaging was damaged",
            "packaging is damaged", "packaging was broken"
        ],
        "Customer Service Complaint": [
            "bad service", "poor service",
            "rude staff", "no response"
        ],
        "Pricing Complaint": [
            "too expensive", "high price",
            "overpriced", "not worth"
        ]
    }

    for category, keywords in complaint_categories.items():
        if any(keyword in text for keyword in keywords):
            return category

    return "No Specific Complaint"


def create_dashboard(review_text):

    if not isinstance(review_text, str):
        review_text = ""

    reviews = [
        review.strip()
        for review in review_text.split("\n")
        if review.strip()
    ]

    df, summary = analyse_multiple_reviews(reviews)

    if df.empty:
        return (
            "## No reviews submitted yet.",
            df,
            px.bar(title="No customer reviews available")
        )

    summary_text = f"""
## INSIGHTIQ MANAGEMENT REPORT

**Total Reviews:** {summary['Total Reviews']}

**Positive:** {summary['Positive']}

**Negative:** {summary['Negative']}

**Neutral:** {summary['Neutral']}
"""

    sentiment_counts = (
        df["Sentiment"]
        .value_counts()
        .reindex(
            ["Positive", "Negative", "Neutral"],
            fill_value=0
        )
        .rename_axis("Sentiment")
        .reset_index(name="Count")
    )

    chart = px.bar(
        sentiment_counts,
        x="Sentiment",
        y="Count",
        title="Customer Sentiment Distribution",
        text="Count"
    )

    chart.update_layout(
        xaxis_title="Sentiment",
        yaxis_title="Number of Reviews"
    )

    return summary_text, df, chart



with gr.Blocks(theme=gr.themes.Soft()) as demo:

    gr.Markdown("# InsightIQ")
    gr.Markdown("### AI Customer Insight Machine")
    gr.Markdown("Developed by Ashish Prasad")

    review_input = gr.Textbox(
        label="Customer Reviews",
        placeholder="Enter one customer review per line...",
        lines=10
    )

    analyse_button = gr.Button(
        "Analyse Customer Reviews",
        variant="primary"
    )

    report_output = gr.Markdown()
    table_output = gr.Dataframe(interactive=False)
    chart_output = gr.Plot()

    analyse_button.click(
        fn=create_dashboard,
        inputs=review_input,
        outputs=[report_output, table_output, chart_output]
    )

demo.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 10000)),
    debug=False
)
import os
import re
import pandas as pd
import gradio as gr
import plotly.express as px
import os
Prepare InsightIQ for Render deployment
    
