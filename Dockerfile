FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir -r requirements.txt
ENV FLASK_APP=input.py
ENV SECRET_KEY=changeme
ENV PAYMENT_TOKEN=changeme
ENV ADMIN_TOKEN=changeme
EXPOSE 5000
CMD ["python","input.py"]
