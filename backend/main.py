from dotenv import load_dotenv
from fastapi import FastAPI
from google import genai
from google.genai import types
import os
import psycopg
from psycopg.rows import dict_row
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator

US_STATES = """Alabama,Alaska,Arizona,Arkansas,California,Colorado,Connecticut,
Delaware,Florida,Georgia,Hawaii,Idaho,Illinois,Indiana,Iowa,Kansas,Kentucky,
Louisiana,Maine,Maryland,Massachusetts,Michigan,Minnesota,Mississippi,Missouri,
Montana,Nebraska,Nevada,New Hampshire,New Jersey,New Mexico,New York,
North Carolina,North Dakota,Ohio,Oklahoma,Oregon,Pennsylvania,Rhode Island,
South Carolina,South Dakota,Tennessee,Texas,Utah,Vermont,Virginia,Washington,
West Virginia,Wisconsin,Wyoming"""
STATES = {s.strip().lower(): s.strip() for s in US_STATES.split(",")}

load_dotenv()
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
client = genai.Client(http_options=types.HttpOptions(timeout=30_000))
@app.get("/hello")
def hello():
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents="Say hello in one sentence.",
    )
    return {"reply": response.text}


class Company(BaseModel):
    name: str
    industry: str
    description: str
    email: str
    states: list[str]           
    website: str | None = None
    
class ICP(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)  # ignore extra spaces
    industry: str = Field(min_length=3, max_length=100)
    state: str
    what_they_do: str = Field(min_length=5, max_length=300)

    @field_validator("state")
    @classmethod
    def real_state(cls, value):
        if value.lower() not in STATES:
            raise ValueError("Unknown US state")
        return STATES[value.lower()]

@app.post("/companies")
def add_company(company: Company):
    with psycopg.connect(
        host="localhost", port=5432, dbname="ai_sdr",
        user="postgres", password=os.environ["DB_PASSWORD"],
        row_factory=dict_row,
    ) as conn:
        return conn.execute(
            """INSERT INTO companies (name, industry, description, email, states, website)
               VALUES (%s, %s, %s, %s, %s, %s) RETURNING *""",
            (company.name, company.industry, company.description,
            company.email, company.states, company.website),
        ).fetchone()
        
@app.get("/companies")
def list_companies():
    with psycopg.connect(
        host="localhost", port=5432, dbname="ai_sdr",
        user="postgres", password=os.environ["DB_PASSWORD"],
        row_factory=dict_row,
    ) as conn:
        return conn.execute("SELECT * FROM companies ORDER BY id").fetchall()
    

@app.post("/search")
def search(icp: ICP):
    query = f"{icp.industry} companies in {icp.state} that {icp.what_they_do}"
    return {"query": query}


@app.post("/search")
def search(icp: ICP):
    check = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents="Do these describe a real kind of business? Reply only YES or NO.\n"
                f"Industry: {icp.industry}\nWhat they do: {icp.what_they_do}",
    )
    if not check.text.strip().upper().startswith("YES"):
        check = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents="Judge each field separately. Reply INDUSTRY if the industry is not real, "
                "ACTIVITY if the activity is not something a business does, "
                "both words if both are wrong, or OK.\n"
                f"Industry: {icp.industry}\nActivity: {icp.what_they_do}",
    )
    answer = check.text.upper()
    errors = []
    if "INDUSTRY" in answer:
        errors.append("Industry: please enter a real industry.")
    if "ACTIVITY" in answer:
        errors.append("What they do: please describe a real activity.")
    if errors:
        raise HTTPException(400, " ".join(errors))    
    return {"query": f"{icp.industry} companies in {icp.state} that {icp.what_they_do}"}
