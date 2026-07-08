import os
import time
import google.generativeai as genai

# 1. הגדרת מפתח ה-API של Google AI Studio (תומך במפתחות החדשים המתחילים ב-AQ)
GOOGLE_API_KEY = "הכנס_כאן_את_מפתח_ה-AQ_האמיתי_שלך"
genai.configure(api_key=GOOGLE_API_KEY)

def generate_subtitles(video_path, target_language="Hebrew"):
    print(f"1. מעלה את הקובץ {video_path} ל-Google AI Studio...")
    
    # העלאת קובץ הוידאו לשרתים של גוגל לצורך עיבוד
    video_file = genai.upload_file(path=video_path)
    print(f"הקובץ הועלה בהצלחה. מזהה קובץ: {video_file.name}")

    # ווידאו דורש זמן עיבוד קצר בשרת של גוגל לפני שניתן לשאול עליו שאלות
    print("2. המתן שה-AI יסיים לנתח את הוידאו (זה עשוי לקחת כדקה)...")
    while video_file.state.name == "PROCESSING":
        time.sleep(5)
        video_file = genai.get_file(video_file.name)
        print(".", end="", flush=True)
        
    if video_file.state.name == "FAILED":
        raise ValueError(f"עיבוד הקובץ נכשל: {video_file.error.message}")
        
    print("\nהעיבוד הושלם! ה-AI מתחיל בתמלול ותרגום...")

    # 2. שימוש בדגם Gemini 1.5 Flash (הדגם המהיר והחזק ביותר לוידאו ואודיו)
    model = genai.GenerativeModel(model_name="gemini-1.5-flash")

    # 3. הגדרת הפרומפט (ההנחיה) לבינה המלאכותית
    prompt = f"""
    Analyze this video. 
    1. Transcribe everything that is being said.
    2. Translate the transcription into {target_language}.
    3. Output the result STRICTLY in standard SRT subtitle format. 
    Make sure the timestamps (00:00:00,000 --> 00:00:00,000) are perfectly synced with the audio.
    Do not include any explanation or extra text, only the raw SRT content.
    """

    # שליחת הבקשה ל-AI
    response = model.generate_content([video_file, prompt])

    # 4. מחיקת הקובץ מהשרת של גוגל לאחר הסיום (לשמירה על פרטיות ומקום)
    genai.delete_file(video_file.name)
    print("הקובץ נמחק מהענן של גוגל מטעמי אבטחה.")

    return response.text

# הרצה לדוגמה של הקוד:
if __name__ == "__main__":
    # שם קובץ הוידאו שנמצא אצלך במחשב באותה תיקייה
    movie_path = "sample_movie.mp4" 
    
    try:
        srt_result = generate_subtitles(movie_path, target_language="Hebrew")
        
        # שמירת התוצאה לקובץ כתוביות אמיתי
        output_filename = "movie_subtitles.srt"
        with open(output_filename, "w", encoding="utf-8") as f:
            f.write(srt_result)
            
        print(f"\nהצלחה! קובץ הכתוביות האמיתי נוצר ונשמר בשם: {output_filename}")
        
    except Exception as e:
        print(f"\nהתרחשה שגיאה: {e}")
