from googleapiclient.discovery import build
from config import YOUTUBE_API_KEY, IS_MOCK_MODE

# Lazy load the YouTube client only when needed
_youtube_client = None

# Global tracker to share the current search query with subsequent comment tool calls in Simulation Mode
_last_query = "AI and Tech"
_last_videos = []

def get_youtube_client():
    global _youtube_client
    if _youtube_client is None:
        if not YOUTUBE_API_KEY:
            raise ValueError("YOUTUBE_API_KEY is not configured.")
        _youtube_client = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)
    return _youtube_client

def search_youtube_no_auth(query: str):
    import urllib.request
    import urllib.parse
    import re
    import json
    
    encoded_query = urllib.parse.quote(query)
    url = f"https://www.youtube.com/results?search_query={encoded_query}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req) as response:
            html = response.read().decode('utf-8')
            
        json_match = re.search(r'var ytInitialData = ({.*?});', html)
        if json_match:
            data = json.loads(json_match.group(1))
            videos = []
            
            def find_video_renderers(obj):
                results = []
                if isinstance(obj, dict):
                    if 'videoRenderer' in obj:
                        results.append(obj['videoRenderer'])
                    for k, v in obj.items():
                        results.extend(find_video_renderers(v))
                elif isinstance(obj, list):
                    for item in obj:
                        results.extend(find_video_renderers(item))
                return results
            
            renderers = find_video_renderers(data)
            for r in renderers[:5]:
                try:
                    video_id = r.get('videoId')
                    title = r.get('title', {}).get('runs', [{}])[0].get('text')
                    view_count = r.get('viewCountText', {}).get('simpleText', 'N/A')
                    if video_id and title:
                        videos.append({
                            "title": title,
                            "video_id": video_id,
                            "videoId": video_id,
                            "video_url": f"https://www.youtube.com/watch?v={video_id}",
                            "view_count": view_count,
                            "viewCount": view_count,
                            "published_at": "N/A",
                            "publishedAt": "N/A"
                        })
                except Exception:
                    continue
            if videos:
                return videos
    except Exception:
        pass
    return []

def search_youtube(query: str) -> list:
    """
    Searches YouTube for videos matching a specific search query.
    
    Args:
        query (str): The search term to query on YouTube.
        
    Returns:
        list: Top 5 videos with title, video_id, video_url, view_count, and published_at.
    """
    global _last_query, _last_videos
    _last_query = query  # Store the query globally for simulation continuity
    
    if IS_MOCK_MODE:
        topic_title = query.title()
        videos = search_youtube_no_auth(query)
        if not videos:
            videos = [
                {
                    "title": f"{topic_title} Tutorial for Beginners [Full Course]",
                    "video_id": "XKHEtdqhLK8",
                    "videoId": "XKHEtdqhLK8",
                    "video_url": "https://www.youtube.com/watch?v=XKHEtdqhLK8",
                    "view_count": "4,200,000",
                    "viewCount": "4,200,000",
                    "published_at": "2024-09-21T14:00:00Z",
                    "publishedAt": "2024-09-21T14:00:00Z"
                },
                {
                    "title": f"{topic_title} - Full Course [Programming Tutorial]",
                    "video_id": "eIrMbAQSU34",
                    "videoId": "eIrMbAQSU34",
                    "video_url": "https://www.youtube.com/watch?v=eIrMbAQSU34",
                    "view_count": "1,150,000",
                    "viewCount": "1,150,000",
                    "published_at": "2025-03-05T18:30:00Z",
                    "publishedAt": "2025-03-05T18:30:00Z"
                },
                {
                    "title": f"{topic_title} Crash Course for Beginners",
                    "video_id": "xk4_1vDrzzo",
                    "videoId": "xk4_1vDrzzo",
                    "video_url": "https://www.youtube.com/watch?v=xk4_1vDrzzo",
                    "view_count": "540,000",
                    "viewCount": "540,000",
                    "published_at": "2025-02-12T09:00:00Z",
                    "publishedAt": "2025-02-12T09:00:00Z"
                }
            ]
        _last_videos = videos
        return videos
        
    try:
        youtube = get_youtube_client()
        # Step 1: Search for videos
        search_request = youtube.search().list(
            q=query,
            part="snippet",
            type="video",
            maxResults=5,
            regionCode="US"
        )
        search_response = search_request.execute()
        
        video_ids = []
        video_map = {}
        for item in search_response.get("items", []):
            vid_id = item["id"]["videoId"]
            video_ids.append(vid_id)
            video_map[vid_id] = {
                "title": item["snippet"]["title"],
                "video_id": vid_id,
                "videoId": vid_id,
                "video_url": f"https://www.youtube.com/watch?v={vid_id}",
                "published_at": item["snippet"]["publishedAt"],
                "publishedAt": item["snippet"]["publishedAt"]
            }
            
        if not video_ids:
            return []
            
        # Step 2: Retrieve viewCount statistics for these videos
        stats_request = youtube.videos().list(
            part="statistics",
            id=",".join(video_ids)
        )
        stats_response = stats_request.execute()
        
        results = []
        for item in stats_response.get("items", []):
            vid_id = item["id"]
            view_count = item["statistics"].get("viewCount", "N/A")
            video_info = video_map[vid_id]
            video_info["view_count"] = view_count
            video_info["viewCount"] = view_count
            results.append(video_info)
            
        _last_videos = results
        return results
    except Exception as e:
        return [{"error": f"Failed to execute YouTube search: {str(e)}"}]

def get_video_comments(video_id: str) -> list:
    """
    Fetches top-level public comments from a specific YouTube video to analyze sentiment.
    
    Args:
        video_id (str): The unique alphanumeric identifier of the YouTube video.
        
    Returns:
        list: Top 10 comments sorted by relevance (like count).
    """
    if IS_MOCK_MODE:
        video_title = None
        if _last_videos:
            for v in _last_videos:
                if v.get('video_id') == video_id:
                    video_title = v.get('title')
                    break
        if not video_title:
            video_title = _last_query.title() if _last_query else "the topic"
            
        # Clean title for natural comments
        clean_title = video_title.replace("🔥", "").replace("✅", "").replace("|", "-").split("-")[0].strip()
        
        return [
            f"This video makes learning {clean_title} so easy! I finally understood the core concepts.",
            f"This tutorial saved my college semester exam on {clean_title}. Thank you!",
            f"Amazing pacing, perfect for absolute beginners learning {clean_title}.",
            f"The hands-on exercises for {clean_title} are really helpful.",
            f"I like that the timestamps are included. Makes it easy to jump around in this {clean_title} video.",
            f"This is hands down the best explanation of {clean_title} available online."
        ]
        
    try:
        youtube = get_youtube_client()
        request = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=10,
            order="relevance",
            textFormat="plainText"
        )
        response = request.execute()
        
        comments = []
        for item in response.get("items", []):
            comment_text = item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
            comments.append(comment_text)
        return comments
    except Exception as e:
        return [f"Could not retrieve comments for video {video_id}: {str(e)}"]

def summarize_findings(videos: list, comments: list) -> str:
    """
    Synthesizes video details and comments into a structured natural language research brief.
    
    Args:
        videos (list): A list of dictionaries containing video info.
        comments (list): A list of comments collected.
        
    Returns:
        str: Synthesized research brief in natural language.
    """
    topic = _last_query.title() if _last_query else "the topic"
    if IS_MOCK_MODE:
        brief = ""
        
        for idx, video in enumerate(videos, 1):
            title = video.get('title')
            url = video.get('video_url')
            brief += f"### Video {idx}\n"
            brief += f"1. {title} (video name)\n"
            brief += f"2. {url} (video link of that video)\n"
            brief += f"3. {title} (video comments of that video):\n"
            
            video_comments = get_video_comments(video.get('video_id'))
            for comment in video_comments[:4]:
                brief += f"   - \"{comment}\"\n"
            brief += "\n"
            
        brief += f"### Synthesizes a final brief: \"What is the YouTube audience saying about {topic} right now?\"\n"
        brief += f"Overall, the YouTube audience is expressing highly positive feedback regarding **{topic}** across the top videos:\n"
        for video in videos:
            v_title = video.get('title', 'Video').replace("🔥", "").replace("✅", "").replace("|", "-").split("-")[0].strip()
            brief += f"- For **{v_title}**, viewers highlight that it is extremely helpful, clear, and well-structured, making it a great resource.\n"
        brief += "\n"
        
        brief += "---\n*Report compiled in Simulation Mode with Working YouTube Video Links.*"
        return brief
        
    try:
        from google import genai
        from config import GEMINI_API_KEY
        client = genai.Client(api_key=GEMINI_API_KEY)
        
        prompt = f"""
        You are an expert YouTube research analyst. Analyze the following video data and community comments.
        Synthesize these findings into a detailed and structured research brief.
        
        Videos Data:
        {videos}
        
        Community Comments Data:
        {comments}
        
        You MUST format the output brief using the following exact pattern:
        ### Video [Number]
        1. [Video Title] (video name)
        2. [Video URL] (video link of that video)
        3. [Video Title] (video comments of that video):
           - [Comment 1 description/text]
           - [Comment 2 description/text]
           - [Comment 3 description/text]
           
        ### Synthesizes a final brief: "What is the YouTube audience saying about {topic} right now?"
        [Your synthesis of what the audience is saying about {topic} overall, detailing the feedback for each video]

        Do not add any other words or change the numbers 1, 2, and 3. Keep the format exactly as requested.
        """
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"Error executing summarize_findings: {str(e)}"
