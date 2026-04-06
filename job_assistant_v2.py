import csv
import os
import re
import webbrowser
from datetime import datetime
from urllib.parse import quote_plus

BASE_FOLDER = "Job_Applications"
TRACKER_FILE = os.path.join(BASE_FOLDER, "job_tracker.csv")

def make_folder(path):
    os.makedirs(path, exist_ok=True)

def clean_filename(name):
    return re.sub(r'[^A-Za-z0-9._-]', '_', name)

def clean_text(text):
    return re.sub(r"\s+", " ", text.strip())

def tokenize(text):
    words = re.findall(r"[A-Za-z0-9+#./-]+", text.lower())
    stop_words = {
        "the","and","for","with","you","your","are","this","that","from",
        "have","has","will","our","their","they","into","using","used",
        "use","job","role","work","team","about","who","what","where",
        "when","how","why","can","should","must","all","any","not",
        "but","was","were","been","being","also","more","than","such",
        "each","other","new","high","strong","good","great","best"
    }
    return [w for w in words if len(w)>1 and w not in stop_words]

def extract_keywords(text, max_keywords=20):
    freq={}
    for word in tokenize(text):
        freq[word]=freq.get(word,0)+1
    sorted_words=sorted(freq.items(), key=lambda x:(-x[1],x[0]))
    return [w for w,_ in sorted_words[:max_keywords]]

def read_text_file(path):
    if not path.strip():
        return ""
    if not os.path.exists(path):
        print(f"File not found: {path}")
        return ""
    with open(path,"r",encoding="utf-8") as f:
        return f.read()

def get_resume_text():
    path=input("Enter resume .txt path: ").strip()
    return read_text_file(path)

def get_job_description_text():
    choice=input("Load job description file? (yes/no): ").lower()
    if choice in {"yes","y"}:
        path=input("Enter JD file path: ").strip()
        return read_text_file(path)
    return ""

def resume_match_score(resume_text,jd_text):
    if not resume_text or not jd_text:
        return 0,[],[]
    resume_tokens=set(tokenize(resume_text))
    jd_keywords=extract_keywords(jd_text,25)
    matched=[kw for kw in jd_keywords if kw in resume_tokens]
    missing=[kw for kw in jd_keywords if kw not in resume_tokens]
    score=round((len(matched)/len(jd_keywords))*100) if jd_keywords else 0
    return score,matched[:15],missing[:15]

def build_links(company,role,app_type,location):
    search=f"{company} {role} {app_type} {location}"
    return {
        "LinkedIn":f"https://www.linkedin.com/jobs/search/?keywords={quote_plus(search)}",
        "Indeed":f"https://www.indeed.com/jobs?q={quote_plus(search)}",
        "Glassdoor":f"https://www.glassdoor.com/Job/jobs.htm?sc.keyword={quote_plus(search)}"
    }

def generate_cover_letter(user,company):
    return f"""Dear Hiring Team at {company},

I am applying for the {user['role']} position. I am interested in this role and excited to contribute.

Sincerely,
{user['name']}
"""

def save_file(path,text):
    with open(path,"w",encoding="utf-8") as f:
        f.write(text)

def main():
    make_folder(BASE_FOLDER)
    user={
        "name":input("Name: "),
        "role":input("Role: "),
        "location":input("Location: ")
    }
    companies=input("Companies (comma separated): ").split(",")

    for c in companies:
        c=c.strip()
        if not c: continue
        folder=os.path.join(BASE_FOLDER,clean_filename(c))
        make_folder(folder)

        links=build_links(c,user["role"],"",user["location"])
        save_file(os.path.join(folder,"links.txt"), str(links))

        cl=generate_cover_letter(user,c)
        save_file(os.path.join(folder,"cover_letter.txt"), cl)

    print("Done")

if __name__=="__main__":
    main()
