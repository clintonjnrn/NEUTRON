import pywhatkit
import wikipedia
import webbrowser

def google_search(query):
    pywhatkit.search(query)
    return f"Searching Google for {query}..."

def play_youtube(topic):
    pywhatkit.playonyt(topic)
    return f"Playing {topic} on YouTube."

def search_youtube(query):
    url = f"https://www.youtube.com/results?search_query={query}"
    webbrowser.open(url)
    return f"Searching YouTube for '{query}'..."

def get_weather(location):
    url = f"https://www.google.com/search?q=weather in {location}"
    webbrowser.open(url)
    return f"Fetching weather for {location}..."

def search_maps(location):
    url = f"https://www.google.com/maps/search/{location}"
    webbrowser.open(url)
    return f"Searching Google Maps for '{location}'..."

def search_news(query):
    url = f"https://news.google.com/search?q={query}"
    webbrowser.open(url)
    return f"Searching Google News for '{query}'..."

def search_images(query):
    url = f"https://www.google.com/search?tbm=isch&q={query}"
    webbrowser.open(url)
    return f"Searching Google Images for '{query}'..."

def open_url(url):
    if not url.startswith("http"):
        url = "https://" + url
    webbrowser.open(url)
    return f"Opening {url}..."

def send_whatsapp(number, message):
    pywhatkit.sendwhatmsg_instantly(number, message, wait_time=15, tab_close=True)
    return f"Sending message to {number}."

def wiki_summary(query):
    wikipedia.set_lang("en")
    try:
        # Use wikipedia.search to get the best matching page title first
        search_results = wikipedia.search(query)
        if search_results:
            return wikipedia.summary(search_results[0], sentences=2, auto_suggest=False)
        else:
            return f"I couldn't find a specific Wikipedia entry for '{query}'."
    except (wikipedia.exceptions.DisambiguationError, wikipedia.exceptions.PageError):
        return f"I couldn't find a specific Wikipedia entry for '{query}'."