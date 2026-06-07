from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse
import redis
import shortuuid

app = FastAPI()
r = redis.Redis(host='redis', port=6379, db=0, decode_responses=True)

@app.get("/", response_class=HTMLResponse)
def index():
    return """
    <html>
        <head><script src="https://cdn.tailwindcss.com"></script></head>
        <body class="bg-gray-100 flex items-center justify-center h-screen">
            <div class="bg-white p-8 rounded shadow-lg">
                <h1 class="text-2xl font-bold mb-4">URL Shortener</h1>
                <input id="url" class="border p-2 w-full mb-4" placeholder="ჩასვით ლინკი...">
                <button onclick="shorten()" class="bg-blue-500 text-white p-2 w-full">დაამოკლე!</button>
                <div id="result" class="mt-4 text-blue-600 font-bold"></div>
            </div>
            <script>
                async function shorten() {
                    const url = document.getElementById('url').value;
                    const res = await fetch('/shorten?url=' + encodeURIComponent(url));
                    const data = await res.json();
                    document.getElementById('result').innerHTML = 'Short URL: <a href="/' + data.key + '">localhost:8000/' + data.key + '</a>';
                }
            </script>
        </body>
    </html>
    """

@app.get("/shorten")
def shorten(url: str):
    key = shortuuid.uuid()[:8]
    r.set(key, url)
    return {"key": key}

@app.get("/{key}")
def redirect(key: str):
    url = r.get(key)
    if not url:
        raise HTTPException(status_code=404, detail="Not found")
    return RedirectResponse(url)