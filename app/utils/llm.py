from openai import OpenAI
from app.config import settings

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=settings.OPENROUTER_API_KEY,
)

MODEL_FALLBACK_CHAIN = [
    "google/gemini-2.5-flash",        
    "google/gemini-2.5-flash:free",    
    "meta-llama/llama-3.3-70b-instruct:free",
    "nvidia/llama-3.1-nemotron-70b-instruct:free",
    "microsoft/phi-3-medium-128k-instruct:free"
]

def generate_recommendation_narrative(student_profile: dict, university: dict) -> str:
    """
    Calls OpenRouter to generate an elegant 3-4 sentence justification paragraph.
    Iterates through a model fallback chain if rate limits or errors occur.
    """
    
    prompt = f"""
    You are an elite, premium international academic advisor writing an editorial program justification for Meridian.
    
    Student Profile Context:
    - Target Field of Study: {student_profile.get('field_of_study')}
    - Academic Metrics: GPA {student_profile.get('gpa')}/4.0
    - Target Annual Tuition Budget: ${student_profile.get('budget')} USD
    - Career Goals Statement: "{student_profile.get('career_goal')}"
    
    Matched Institution Details:
    - Name: {university.get('name')}
    - Country: {university.get('country')}
    - Global Academic Rank: #{university.get('rank')}
    - Annual Tuition Fee: ${university.get('tuition_fee_usd')} USD
    - Overall Algorithmic Match Score: {round(university.get('final_match_score', 0) * 100, 1)}%
    
    Instructions:
    Write a concise, high-end, 3-4 sentence justification paragraph. Emphasize how this specific institution directly aligns with their stated career aspirations and addresses their budget and profile. Keep the language scholarly, encouraging, elegant, and professional. 
    Do not use markdown bolding inside the text. Return only the raw text paragraph.
    """

    # Loop through our model array one by one until a call succeeds
    for model_name in MODEL_FALLBACK_CHAIN:
        try:
            print(f"[LLM Engine] Attempting narrative generation with: {model_name}")
            
            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=300
            )
            
            # Extract content text and check that we actually got something back
            content = response.choices[0].message.content
            if content and content.strip():
                print(f"[LLM Engine] Successfully generated text using {model_name}")
                return content.strip()
                
        except Exception as e:
            print(f"[LLM Engine Failover] Model {model_name} failed or rate limited: {str(e)}")
            # Continue the loop to try the next model in the array
            continue

    # Absolute fallback statement if every single model in the chain drops or fails
    print("[LLM Engine Error] All fallback models exhausted. Using hardcoded template.")
    return f"Based on your profile, {university.get('name')} offers an excellent academic framework for pursuing advancements in {student_profile.get('field_of_study')} with a competitive global rank of #{university.get('rank')}."