from groq import Groq
import os
import logging

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def run(**kwargs):
    """
    Summarizer using Groq AI
    """
    input_data = kwargs.get("input") or kwargs.get("content") or []
    user_query = kwargs.get("user_query", "Please summarize the following")  # <-- NEW

    logging.info(f"📝 Summarizer received: {len(input_data) if isinstance(input_data, list) else 0} items")
    
    # Extract text
    if isinstance(input_data, list) and input_data:
        content_parts = [item.get("content", "") for item in input_data if isinstance(item, dict)]
        if not content_parts:
            return "No content available for summarization"
        big_text = "\n\n".join(content_parts)
    else:
        return "No valid input data for summarization"

    # Truncate text if too long
    text_to_summarize = big_text[:6000] if len(big_text) > 6000 else big_text

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": f"You are a helpful assistant. Summarize the following content based on the user request: {user_query}"},
                {"role": "user", "content": text_to_summarize}
            ],
            temperature=0.3,
            max_tokens=1000
        )
        summary = response.choices[0].message.content
        logging.info(f"✅ Summary created successfully: {len(summary)} characters")
        return summary

    except Exception as e:
        logging.error(f"❌ Summarization failed: {str(e)}")
        return create_fallback_summary(content_parts, user_query)

def create_fallback_summary(content_parts, user_query):
    """Fallback: generic summary, not phone-specific"""
    logging.info("🔄 Using fallback summary method")
    combined_text = " ".join(content_parts)
    summary = f"Summary based on user request '{user_query}':\n\n"
    # Just take first 500 chars as a simple summary
    summary += combined_text[:500] + "..." if len(combined_text) > 500 else combined_text
    return summary
