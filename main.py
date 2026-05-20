import time
from fastapi import FastAPI
from celery import Celery
from celery.result import AsyncResult
from pydantic import BaseModel
from typing import Any
from config import CELERY_BROKER_URL, CELERY_RESULT_BACKEND


celery_app = Celery("The_Background_Workers", broker=CELERY_BROKER_URL, backend=CELERY_RESULT_BACKEND)
celery_app.conf.update(task_track_started=True, result_extended=True)


@celery_app.task(name="tasks.add")
def adding(num1: int, num2: int, delay_in_sec:int):
    print(f"[Celery Worker] Starting calculation for {num1} + {num2} for {delay_in_sec} seconds...")
    time.sleep(delay_in_sec)
    result = num1 + num2
    print(f"The Calculation was finished Successfully!!!! Result: {result}")
    return result


@celery_app.task(name="tasks.sub")
def subtracting(num1: int, num2: int, delay_in_sec:int):
    print(f"[Celery Worker] Starting calculation for {num1} - {num2} for {delay_in_sec} seconds...")
    time.sleep(delay_in_sec)
    result = num1 - num2
    print(f"The Calculation was finished Successfully!!!! Result: {result}")
    return result


@celery_app.task(name="tasks.multiply")
def multiplying(num1: int, num2: int, delay_in_sec:int):
    print(f"[Celery Worker] Starting calculation for {num1} * {num2} for {delay_in_sec} seconds...")
    time.sleep(delay_in_sec)
    result = num1 * num2
    print(f"The Calculation was finished Successfully!!!! Result: {result}")
    return result


@celery_app.task(name="tasks.divide")
def dividing(num1: int, num2: int, delay_in_sec:int):
    print(f"[Celery Worker] Starting calculation for {num1} / {num2} for {delay_in_sec} seconds...")
    time.sleep(delay_in_sec)
    result = num1 / num2
    print(f"The Calculation was finished Successfully!!!! Result: {result}")
    return result


@celery_app.task(name="tasks.floordivision")
def floordivision(num1: int, num2: int, delay_in_sec:int):
    print(f"[Celery Worker] Starting calculation for {num1} // {num2} for {delay_in_sec} seconds...")
    time.sleep(delay_in_sec)
    result = num1 // num2
    print(f"The Calculation was finished Successfully!!!! Result: {result}")
    return result


@celery_app.task(name="tasks.modulus")
def modulus(num1: int, num2: int, delay_in_sec:int):
    print(f"[Celery Worker] Starting calculation for {num1} % {num2} for {delay_in_sec} seconds...")
    time.sleep(delay_in_sec)
    result = num1 % num2
    print(f"The Calculation was finished Successfully!!!! Result: {result}")
    return result


app = FastAPI(title="Doing Mathematical Operations", version="1.0.0")
class TaskInput(BaseModel):
    number_one: int
    number_two: int
    delay_in_sec: int


@app.post("/run-task", status_code=202)
def run_task(payload: TaskInput):
    task_add = adding.delay(payload.number_one, payload.number_two, payload.delay_in_sec)
    task_sub = subtracting.delay(payload.number_one, payload.number_two, payload.delay_in_sec)
    task_mul = multiplying.delay(payload.number_one, payload.number_two, payload.delay_in_sec)
    task_div = dividing.delay(payload.number_one, payload.number_two, payload.delay_in_sec)
    task_floor = floordivision.delay(payload.number_one, payload.number_two, payload.delay_in_sec)
    task_modulo = modulus.delay(payload.number_one, payload.number_two, payload.delay_in_sec)
    return {
        "message": "Task submitted successfully to - The Background Workers!!!!",
        "tasks_ids": {
            "addition_id": task_add.id,
            "subtraction_id": task_sub.id,
            "multiplication_id": task_mul.id,
            "division_id": task_div.id,
            "floordivision_id": task_floor.id,
            "modulus_id": task_modulo.id
        }
        
    }


@app.get("/task-status/{task_id}")
def get_job_status(task_id: str):
    
    task_result = AsyncResult(task_id, app=celery_app)
    
   
    current_status = task_result.status.lower()
        
    
    response = {"status": current_status}
    
    if task_result.status == "SUCCESS":
        response["result"] = task_result.result
        
    return response
