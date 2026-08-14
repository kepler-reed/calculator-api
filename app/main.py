"""Калькулятор на FastAPI с красивым Swagger UI и визуальной страничкой."""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from pydantic import BaseModel, Field

BASE = Path(__file__).parent

app = FastAPI(
    title="Калькулятор API",
    description=(
        "Простой REST API для арифметических вычислений. "
        "Поддерживает +, -, *, /, ** (степень), % (остаток). "
        "Все выражения вычисляются безопасным парсером."
    ),
    version="1.1.0",
    contact={"name": "Кеплер", "url": "https://github.com/kepler-reed"},
    license_info={"name": "MIT"},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Модели ----------

class CalcIn(BaseModel):
    a: float = Field(..., description="Первый операнд", examples=[10])
    b: float = Field(..., description="Второй операнд", examples=[5])
    op: str = Field(
        ..., description="Операция: +, -, *, /, **, %", examples=["+"],
    )
    model_config = {"json_schema_extra": {"examples": [{"a": 10, "b": 5, "op": "+"}]}}


class CalcOut(BaseModel):
    a: float
    b: float
    op: str
    result: float
    expression: str


class ExprIn(BaseModel):
    expression: str = Field(
        ...,
        description="Арифметическое выражение (только цифры, операторы и скобки)",
        examples=["(2+3)*4"],
    )
    model_config = {
        "json_schema_extra": {
            "examples": [
                {"expression": "2+2*2"},
                {"expression": "(10-3)/2"},
                {"expression": "2**8"},
            ],
        },
    }


class ExprOut(BaseModel):
    expression: str
    result: float


# ---------- Логика ----------

OPS = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "/": lambda a, b: a / b,
    "**": lambda a, b: a ** b,
    "%": lambda a, b: a % b,
}


def safe_eval(expr):
    if not expr:
        raise HTTPException(status_code=400, detail="Пустое выражение")
    cleaned = expr.replace(" ", "")
    allowed = set("0123456789+-*/%().^")
    if not all(c in allowed for c in cleaned):
        raise HTTPException(
            status_code=400,
            detail="Недопустимые символы. Разрешены: цифры, + - * / % ( )",
        )
    cleaned = cleaned.replace("^", "**")
    try:
        result = eval(cleaned, {"__builtins__": {}}, {})  # noqa: S307 — sandbox
    except ZeroDivisionError:
        raise HTTPException(status_code=400, detail="Деление на ноль")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Ошибка: {e}")
    if not isinstance(result, (int, float)) or result != result:
        raise HTTPException(status_code=400, detail="Некорректный результат")
    return float(result)


# ---------- API ----------

@app.get("/api", tags=["meta"], summary="Корень API")
def root_api():
    return {
        "name": "Калькулятор API",
        "version": "1.1.0",
        "ui": "/",
        "docs": "/docs",
        "openapi": "/openapi.json",
        "endpoints": ["/calc", "/expr", "/ops"],
    }


@app.get("/ops", tags=["meta"], summary="Список поддерживаемых операций")
def list_ops():
    return {
        "binary": list(OPS.keys()),
        "expression_chars": "0-9 . + - * / % ( )",
    }


@app.post(
    "/calc",
    response_model=CalcOut,
    tags=["calc"],
    summary="Бинарная операция над двумя числами",
)
def calc(payload: CalcIn):
    if payload.op not in OPS:
        raise HTTPException(
            status_code=400,
            detail=f"Неизвестная операция '{payload.op}'. Допустимо: {list(OPS)}",
        )
    if payload.op == "/" and payload.b == 0:
        raise HTTPException(status_code=400, detail="Деление на ноль")
    if payload.op == "%" and payload.b == 0:
        raise HTTPException(status_code=400, detail="Деление по модулю на ноль")
    result = OPS[payload.op](payload.a, payload.b)
    return CalcOut(
        a=payload.a, b=payload.b, op=payload.op,
        result=result, expression=f"{payload.a} {payload.op} {payload.b}",
    )


@app.post(
    "/expr",
    response_model=ExprOut,
    tags=["calc"],
    summary="Вычислить произвольное выражение",
)
def expr(payload: ExprIn):
    result = safe_eval(payload.expression)
    return ExprOut(expression=payload.expression, result=result)


@app.get("/healthz", tags=["meta"], summary="Healthcheck")
def healthz():
    return {"status": "ok"}


# ---------- UI ----------

# Статический UI на корне /
@app.get("/", include_in_schema=False)
def ui():
    return FileResponse(BASE / "static" / "index.html")
