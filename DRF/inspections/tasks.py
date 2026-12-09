from celery import shared_task

from .services import execute_inspection


@shared_task
def run_inspection_task(job_id):

    execute_inspection(job_id)