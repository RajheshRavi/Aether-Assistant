import os
#from flask import Flask, request, send_file
from fastapi import FastAPI , Query, BackgroundTasks
from fastapi.responses import FileResponse
import uuid
from pykokoro import KokoroPipeline, PipelineConfig, GenerationConfig
import soundfile as sf
from typing import Annotated

app = FastAPI()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TMP_OP_DIR = os.path.normpath(os.path.join(BASE_DIR, '../tmp_op'))
os.makedirs(TMP_OP_DIR, exist_ok=True)

@app.get("/")
async def home():
    return "/ -> home\n /gen_audio -> to generate audio. You are Welcome!!! Thank you very much! See you again!"

def cleanup(file_path):
    try:
        if os.path.exists(file_path) :
            os.remove(file_path)
    except Exception as e:
        print(str(e))

@app.get("/gen_audio")
def gen_audio(backgroundTask: BackgroundTasks,text: Annotated[str, Query(min_length=1)], voice: Annotated[str, Query()] = 'af_sarah' ):
    #text = request.args.get('Text', '')
    session_id = str(uuid.uuid4())
    file_name = session_id+'.wav'
    file_path = os.path.join(TMP_OP_DIR, file_name)
    config = PipelineConfig(
        voice=voice,
        generation=GenerationConfig(lang="en-us")
    )
    try:
        pipe = KokoroPipeline(config)
        res = pipe.run(text)
        sf.write(file_path, res.audio, res.sample_rate)
        backgroundTask.add_task(cleanup, file_path)
    except Exception as e:
        return {"Status": "Error", "Cause":str(e)} 
    return FileResponse(
        path=file_path,
        media_type = "audio/wav",
        filename = file_name
    )
    
    
if __name__ == "__main__":
    # app.run()
    pass