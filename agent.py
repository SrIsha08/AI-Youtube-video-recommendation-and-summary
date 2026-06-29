import time
from google import genai
from google.genai.types import Content, Part
from config import GEMINI_API_KEY, IS_MOCK_MODE
from tools import search_youtube, get_video_comments, summarize_findings

# SYSTEM INSTRUCTION to shape agent behavior
SYSTEM_PROMPT = """
You are an autonomous YouTube AI Research Agent. Your job is to research AI topics by querying YouTube, selecting the 2-3 most educational videos, extracting their comments, and writing a comprehensive summary report.

You must decide which tool to call, in what order, and when to stop.

You have access to these exact tools:
- search_youtube
- get_video_comments
- summarize_findings

Rules:
1. Start by searching for the user's topic using search_youtube.
2. Select the top 2-3 relevant videos. Fetch comments for each video sequentially using get_video_comments.
3. Once you gather search data and comments, you must call the summarize_findings tool to compile and output your final research brief. Stop loop actions immediately once summarize_findings is completed.
"""

def run_simulated_research_agent(user_query: str):
    """
    Simulates the ReAct agent loop using search_youtube, get_video_comments, and summarize_findings.
    """
    import config
    verbose = config.VERBOSE
    
    if verbose:
        print(f"\n[Agent Initialization] Starting research on: '{user_query}'")
        time.sleep(0.5)
        
        # Cycle 1: Search
        print("\n--- Agent Loop Cycle 1 ---")
        time.sleep(0.5)
        print(f"[Agent Thought]: I need to search YouTube for videos about the topic '{user_query}' using search_youtube.")
        time.sleep(0.5)
        print(f"[Tool Execution] Agent requested execution of 'search_youtube' with args: {{'query': '{user_query}'}}")
        time.sleep(0.5)
    
    videos = search_youtube(user_query)
    
    if verbose:
        print(f"[Observation]: Received {len(videos)} videos.")
        for idx, video in enumerate(videos, 1):
            print(f"  {idx}. {video['title']} \n     Link: {video['video_url']}\n     Views: {video['view_count']}\n")
        
        # Cycle 2: Fetch Comments for first video
        print("--- Agent Loop Cycle 2 ---")
        time.sleep(0.5)
        print(f"[Agent Thought]: I will retrieve public comments for the first video '{videos[0]['title']}' to analyze user sentiment.")
        time.sleep(0.5)
        print(f"[Tool Execution] Agent requested execution of 'get_video_comments' with args: {{'video_id': '{videos[0]['video_id']}'}}")
        time.sleep(0.5)
        
    comments_1 = get_video_comments(videos[0]['video_id'])
    
    if verbose:
        print(f"[Observation]: Received {len(comments_1)} top comments.")
        for comment in comments_1[:3]:
             print(f"  - \"{comment}\"")
             
        # Cycle 3: Fetch Comments for second video
        print("\n--- Agent Loop Cycle 3 ---")
        time.sleep(0.5)
        print(f"[Agent Thought]: I will now fetch comments for the second video '{videos[1]['title']}' to gather more sentiment context.")
        time.sleep(0.5)
        print(f"[Tool Execution] Agent requested execution of 'get_video_comments' with args: {{'video_id': '{videos[1]['video_id']}'}}")
        time.sleep(0.5)
        
    comments_2 = get_video_comments(videos[1]['video_id'])
    
    if verbose:
        print(f"[Observation]: Received {len(comments_2)} top comments.")
        for comment in comments_2[:3]:
             print(f"  - \"{comment}\"")
             
        # Cycle 4: Fetch Comments for third video
        print("\n--- Agent Loop Cycle 4 ---")
        time.sleep(0.5)
        print(f"[Agent Thought]: I will now fetch comments for the third video '{videos[2]['title']}' to gather more sentiment context.")
        time.sleep(0.5)
        print(f"[Tool Execution] Agent requested execution of 'get_video_comments' with args: {{'video_id': '{videos[2]['video_id']}'}}")
        time.sleep(0.5)
        
    comments_3 = get_video_comments(videos[2]['video_id'])
    
    if verbose:
        print(f"[Observation]: Received {len(comments_3)} top comments.")
        for comment in comments_3[:3]:
             print(f"  - \"{comment}\"")
    
        # Cycle 5: Summarize Findings Tool Call
        print("\n--- Agent Loop Cycle 5 ---")
        time.sleep(0.5)
        print("[Agent Thought]: I have gathered search results and comment feedback. I will now invoke summarize_findings to compile the final research brief.")
        time.sleep(0.5)
        
        combined_comments = comments_1 + comments_2 + comments_3
        print(f"[Tool Execution] Agent requested execution of 'summarize_findings' with args: {{'videos': {videos[:3]}, 'comments': {combined_comments[:9]}}}")
        time.sleep(0.5)
    else:
        combined_comments = comments_1 + comments_2 + comments_3
        
    brief_report = summarize_findings(videos[:3], combined_comments[:9])
    
    if verbose:
        print(f"[Observation]: summarize_findings compiled the report successfully.")
        print("\n[Agent Loop Finished] Final brief compiled successfully.")
        print("\n======================= FINAL RESEARCH BRIEF =======================\n")
        
    print(brief_report)
    
    # Save the file locally as a markdown brief
    filename = f"research_brief_{user_query.replace(' ', '_').lower()}.md"
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(brief_report)
        if verbose:
            print(f"[✓] Research Brief saved successfully to: {filename}")
    except Exception as e:
        if verbose:
            print(f"Error saving brief to file: {e}")


def run_research_agent(user_query: str):
    """
    Manages the manual ReAct agent loop using native Gemini Function Calling.
    """
    if IS_MOCK_MODE:
        run_simulated_research_agent(user_query)
        return

    import config
    verbose = config.VERBOSE
    if verbose:
        print(f"\n[Agent Initialization] Starting research on: '{user_query}'")
    
    # Initialize the Gemini Client
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    # Map string tool names to actual executable Python functions
    available_tools = {
        "search_youtube": search_youtube,
        "get_video_comments": get_video_comments,
        "summarize_findings": summarize_findings
    }
    
    # Maintain a structured thread history for chat continuity
    chats = [
        Content(role="user", parts=[Part.from_text(text=user_query)])
    ]
    
    max_iterations = 10
    iteration = 0
    
    while iteration < max_iterations:
        iteration += 1
        if verbose:
            print(f"\n--- Agent Loop Cycle {iteration} ---")
        
        # Send the full history along with declared tools to Gemini
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=chats,
            config={
                "system_instruction": SYSTEM_PROMPT,
                "tools": [{"function_declarations": [
                    {
                        "name": "search_youtube",
                        "description": "Searches YouTube for videos matching a query.",
                        "parameters": {
                            "type": "OBJECT",
                            "properties": {"query": {"type": "STRING", "description": "The search term."}},
                            "required": ["query"]
                        }
                    },
                    {
                        "name": "get_video_comments",
                        "description": "Fetches top comments from a specific video ID.",
                        "parameters": {
                            "type": "OBJECT",
                            "properties": {"video_id": {"type": "STRING", "description": "The exact video ID."}},
                            "required": ["video_id"]
                        }
                    },
                    {
                        "name": "summarize_findings",
                        "description": "Compiles a final research brief as natural language given collected videos and comments.",
                        "parameters": {
                            "type": "OBJECT",
                            "properties": {
                                "videos": {
                                    "type": "ARRAY",
                                    "items": {"type": "OBJECT"},
                                    "description": "List of collected videos."
                                },
                                "comments": {
                                    "type": "ARRAY",
                                    "items": {"type": "STRING"},
                                    "description": "List of collected comments."
                                }
                            },
                            "required": ["videos", "comments"]
                        }
                    }
                ]}]
            }
        )
        
        # Capture the model's structural response parameters
        model_turn_parts = []
        tool_calls = []
        
        if response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.text:
                    if verbose:
                        print(f"[Agent Thought]: {part.text}")
                    model_turn_parts.append(Part.from_text(text=part.text))
                if part.function_call:
                    tool_calls.append(part.function_call)
                    model_turn_parts.append(part)
        
        # Save the agent's thoughts/decisions into our session history tracking
        chats.append(Content(role="model", parts=model_turn_parts))
        
        # Scenario A: The Agent did not request any tools (or just returned text).
        if not tool_calls:
            if verbose:
                print("\n[Agent Loop Finished] Agent finished without calling further tools.")
                print("\n======================= FINAL OUTPUT =======================\n")
            if response.text:
                print(response.text)
            break
            
        # Scenario B: The Agent requested one or more tool executions
        function_response_parts = []
        should_stop = False
        final_brief_report = None
        
        for call in tool_calls:
            tool_name = call.name
            tool_args = call.args
            
            if verbose:
                print(f"[Tool Execution] Agent requested execution of '{tool_name}' with args: {tool_args}")
            
            if tool_name in available_tools:
                # Dynamically execute the target function using Python keyword arguments unpacking
                tool_output = available_tools[tool_name](**tool_args)
                
                # If the agent calls summarize_findings, this returns our final research brief report.
                if tool_name == "summarize_findings":
                    should_stop = True
                    final_brief_report = tool_output
                
                # Append structured execution result matching Gemini specification schema
                function_response_parts.append(
                    Part.from_function_response(
                        name=tool_name,
                        response={"result": tool_output}
                    )
                )
            else:
                if verbose:
                    print(f"[Error] Tool '{tool_name}' does not exist.")
                function_response_parts.append(
                    Part.from_function_response(
                        name=tool_name,
                        response={"result": f"Error: Tool {tool_name} is invalid."}
                    )
                )
                
        # Send the output observations back down into the timeline history list
        chats.append(Content(role="user", parts=function_response_parts))
        
        # If summarize_findings was called, output and finish the loop.
        if should_stop:
            if verbose:
                print("\n[Agent Loop Finished] Final brief compiled successfully via summarize_findings.")
                print("\n======================= FINAL RESEARCH BRIEF =======================\n")
            print(final_brief_report)
            
            # Save the report locally
            filename = f"research_brief_{user_query.replace(' ', '_').lower()}.md"
            try:
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(final_brief_report)
                if verbose:
                    print(f"[✓] Research Brief saved successfully to: {filename}")
            except Exception as e:
                if verbose:
                    print(f"Error saving brief to file: {e}")
            break
