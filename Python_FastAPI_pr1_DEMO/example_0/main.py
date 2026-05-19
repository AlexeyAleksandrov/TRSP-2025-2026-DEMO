from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def getName():
    return { "message": "Hello MIREA" }

@app.get("/info")
async def getIngo():
    return {
        "university": "MIREA",
        "group": "ЭФБО-09-24",
        "year": 2026
    }