
from flask import Flask,request 
from opentelemetry import context, trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, SimpleSpanProcessor, ConsoleSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.propagate import extract
import requests


app = Flask(__name__)
def configure_tracing():
    # 1. Set up the tracer provider (enables SDK instead of default No-Op)
    resource = Resource.create({"service.name": "payment_service", "service.version": "1.0.0"})
    trace_provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(trace_provider)
       
    # 2. Configure a processor with a ConsoleSpanExporter
    # exporter = OTLPSpanExporter("http://localhost:4318/v1/traces") 
    exporter = ConsoleSpanExporter()
    span_processor = BatchSpanProcessor(exporter)
    trace.get_tracer_provider().add_span_processor(span_processor)

    # 3. Create a tracer
    return trace.get_tracer("payment.tracer.name")
@app.before_request
def before_tracing():
    # Extract the context from the incoming request headers
    token = context.attach(extract(request.headers))
    # Set the extracted context as the current context
    request.environ["context_token"] = token

@app.teardown_request
def teardown_tracing(err):
    # Detach the context after the request is processed
    token = request.environ.get("context_token")
    if token is not None:
        context.detach(token)


def after_tracing():
    # End the current span
    span = trace.get_current_span()
    if span is not None:
        span.end()
tracer = configure_tracing()




@app.route('/charge', methods=['GET'])
@tracer.start_as_current_span("Charge Payment")
def charge():
    span = trace.get_current_span()
    span.set_attributes ({
           "HTTP_REQUEST": request.method,
           "HTTP_CLIENT_IP": request.remote_addr,
           "HTTP_HOST": request.host,
           "HTTP_USER_AGENT": request.user_agent

    })
    return "Payment charged successfully!"

if __name__ == "__main__":
    app.run(port=5000)