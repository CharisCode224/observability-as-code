from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, SimpleSpanProcessor, ConsoleSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.propagate import inject

import requests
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
     
tracer = configure_tracing()

@tracer.start_as_current_span("Process Payment")
def process_payment():

    span = trace.get_current_span()

    span.set_attributes ({
           "user": "john",
           "account_number": "7372349",
           "bank": "Bank0[America]"
    })
    validate_payment_details()
    charge_bank()
   
  
@tracer.start_as_current_span("Validate Payment Details")
def validate_payment_details():
    print("Validating payment details...")

@tracer.start_as_current_span("Charge Bank")
def charge_bank():
    url = "http://localhost:5000/charge"
    with tracer.start_as_current_span("Charge Bank API Call",kind=trace.SpanKind.CLIENT) as span:
        span.set_attributes ({
           "HTTP.url": url,
           "HTTP.method": "GET"
        })
        headers = {}
        inject(headers)
        response = requests.get(url, headers=headers)
        span.add_event("Bank API call completed")
        span.add_event("Bank API response received", {"response.status_code": response.status_code})
        span.set_attribute("http.response.status_code", response.status_code)
        return response


if __name__ == "__main__":
    
    with tracer.start_as_current_span("Payment Service") as parent:
         process_payment()