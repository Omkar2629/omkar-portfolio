FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN BUILD_STATIC=yes python manage.py collectstatic --noinput --verbosity 0
EXPOSE 8080
CMD ["python","start.py"]
