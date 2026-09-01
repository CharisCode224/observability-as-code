from opentelemetry import trace
from opentelemetry.sdk. trace import TracerProvider
from opentelemetry.sdk. trace.export import SimpleSpanProcessor, ConsoleSpanExporter

# 1. Set up the tracer provider (enables SDK instead of default No-Op)
trace.set_tracer_provider(TracerProvider())

# 2. Configure a processor with a ConsoleSpanExporter
span_processor = SimpleSpanProcessor(ConsoleSpanExporter())
trace.get_tracer_provider().add_span_processor(span_processor)

# 3. Create a tracer
tracer = trace.get_tracer("my.tracer.name")

def do_work():
  with tracer.start_as_current_span("parent") as parent:
    print("doing some work ... ")
    with tracer.start_as_current_span("child") as child:
      print("doing some nested work ... ")

def main():
  with tracer.start_as_current_span("main_function_span") as span:
    print("Calling the do_work function")
    do_work()
    print("End: Back from the main function")

if __name__ == "__main__":
  main()