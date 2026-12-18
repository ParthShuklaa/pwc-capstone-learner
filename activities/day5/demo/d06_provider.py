"""Optional GCP: mock adapter parity by default, live Gemini only on explicit opt-in."""
import os
def classify(provider,live=False):
    if not live:return {"provider":provider,"label":"exception","mode":"fixture"}
    if provider!="vertex":raise ValueError("only Vertex live adapter in this lab")
    from google import genai
    client=genai.Client(vertexai=True,project=os.environ["GOOGLE_CLOUD_PROJECT"],location=os.environ["GOOGLE_CLOUD_LOCATION"])
    response=client.models.generate_content(model=os.environ["GEMINI_MODEL"],contents="Synthetic invoice exceeds approved threshold. Return classification only: exception or routine.")
    return {"provider":provider,"label":response.text.strip(),"mode":"live"}
if __name__=="__main__":
    a,b=classify("azure"),classify("vertex")
    assert a["label"]==b["label"];print(a,b)
    if os.getenv("RUN_VERTEX")=="1":print(classify("vertex",True))
