from django.http import HttpResponse, StreamingHttpResponse
from django.views.decorators.csrf import csrf_exempt
import base64, re, time

events = []        # Oxirgi eventlarni saqlash
listeners = []     # SSE ulangan brauzerlar


@csrf_exempt
def hikvision_event(request):
    global events
    if request.method == "POST":
        raw = request.body

        # Multipart bo'laklarga ajratamiz
        parts = re.split(b"--MIME_boundary", raw)
        html_parts = []
        for part in parts:
            if not part.strip():
                continue
            if b"Content-Type: image/jpeg" in part:
                jpeg_data = part.split(b"\r\n\r\n", 1)[1].rstrip(b"--\r\n")
                b64 = base64.b64encode(jpeg_data).decode()
                html_parts.append(f"<img src='data:image/jpeg;base64,{b64}' style='max-width:300px;'><br>")
            else:
                text = part.decode(errors="ignore")
                html_parts.append(f"<pre style='white-space:pre-wrap;font-size:12px;'>{text}</pre>")

        block_html = (
            "<div style='margin:10px;padding:10px;border:1px solid #ccc;'>"
            + "".join(html_parts) +
            "</div>"
        )

        events.append(block_html)
        if len(events) > 20:
            events = events[-20:]

        print("=== Hikvision multipart event qabul qilindi ===")

        return HttpResponse("OK", content_type="text/plain")

    # GET bo'lsa — asosiy sahifani ko'rsatamiz
    html = """
    <html>
    <head>
    <meta charset='utf-8'>
    <title>Hikvision Events</title>
    </head>
    <body>
    <h2>Oxirgi Hikvision Eventlar (jonli)</h2>
    <div id="events">""" + "".join(reversed(events)) + """</div>

    <script>
    var evtSource = new EventSource("/stream/");
    evtSource.onmessage = function(e) {
        var div = document.getElementById("events");
        div.innerHTML = e.data + div.innerHTML;
    };
    </script>
    </body>
    </html>
    """
    return HttpResponse(html)

def stream_events(request):
    # SSE orqali jonli ulanish
    def event_stream():
        resp = StreamingHttpResponse(content_type='text/event-stream')
        listeners.append(resp)
        return resp
    return event_stream()
