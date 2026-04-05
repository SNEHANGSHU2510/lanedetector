import streamlit as st
import cv2
import numpy as np
from lane_detection import LaneDetector
import tempfile
import os
from pathlib import Path
import io
import requests
import time
from datetime import datetime
import threading

st.set_page_config(page_title="Lane Detection & Turn Direction", layout="wide")

# Initialize session state for persistent data across button clicks
if "processed_frames" not in st.session_state:
    st.session_state.processed_frames = []
if "turn_directions" not in st.session_state:
    st.session_state.turn_directions = []
if "output_video_path" not in st.session_state:
    st.session_state.output_video_path = None
if "video_info" not in st.session_state:
    st.session_state.video_info = {}

st.title("🚗 Lane Detection with Turn Direction Guidance")

st.markdown("""
This application detects lanes in video and provides real-time turn direction guidance.
- **Green lines**: Detected lane boundaries
- **Blue dot & line**: Lane center position
- **Turn Direction**: LEFT, RIGHT, or STRAIGHT
""")

# Sidebar controls
st.sidebar.header("⚙️ Settings")

# API Configuration
st.sidebar.header("☁️ Cloud API Configuration")
api_url = st.sidebar.text_input("API Server URL", "http://localhost:5000")
send_to_cloud = st.sidebar.checkbox("Send direction data to cloud", value=False)

# Test API Connection
if st.sidebar.button("🧪 Test API Connection"):
    try:
        response = requests.get(f"{api_url}/api/health", timeout=5)
        if response.status_code == 200:
            st.sidebar.success("✅ API Server is online!")
            st.sidebar.json(response.json())
        else:
            st.sidebar.error(f"❌ API returned status {response.status_code}")
    except Exception as e:
        st.sidebar.error(f"❌ Cannot connect to API: {str(e)}")

# Upload video
uploaded_file = st.sidebar.file_uploader("Upload a video file", type=['mp4', 'avi', 'mov', 'mkv'])

# Lane detection parameters
threshold_deviation = st.sidebar.slider("Turn Sensitivity (pixels)", 10, 100, 30)
confidence_threshold = st.sidebar.slider("Confidence Threshold", 0.0, 1.0, 0.5)

if uploaded_file is not None:
    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
        tmp_file.write(uploaded_file.read())
        temp_video_path = tmp_file.name
    
    # Open video
    cap = cv2.VideoCapture(temp_video_path)
    
    if not cap.isOpened():
        st.error("❌ Error: Could not open the video file")
    else:
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        st.sidebar.info(f"""
        **📹 Video Info:**
        - Resolution: {width}x{height}
        - FPS: {fps}
        - Total Frames: {total_frames}
        """)
        
        # Create two columns for video display
        col1, col2 = st.columns([2, 1])
        
        with col1:
            video_placeholder = st.empty()
            
        with col2:
            # Direction display
            direction_placeholder = st.empty()
            confidence_placeholder = st.empty()
            frame_counter_placeholder = st.empty()
        
        # Processing options
        st.sidebar.header("📊 Processing")
        process_speed = st.sidebar.select_slider(
            "Processing Speed",
            options=["Slow (Every frame)", "Medium (Skip 2)", "Fast (Skip 5)"],
            value="Medium (Skip 2)"
        )
        
        skip_frames = {"Slow (Every frame)": 1, "Medium (Skip 2)": 2, "Fast (Skip 5)": 5}[process_speed]
        
        # Play controls
        col_play, col_download = st.columns(2)
        with col_play:
            start_processing = st.sidebar.button("▶️ Process Video", key="process_btn")
        
        if start_processing:
            # Initialize lane detector
            detector = LaneDetector()
            
            frame_count = 0
            st.sidebar.info("🔄 Processing... This may take a moment")
            progress_bar = st.sidebar.progress(0)
            
            # Create output video path - use MP4 format for browser compatibility
            output_video_path = os.path.join(tempfile.gettempdir(), "lane_detection_output.mp4")
            
            # Collect frames in memory first
            video_frames = []
            frame_count = 0
            
            # Reset video to beginning
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            
            # Clear previous session data
            st.session_state.processed_frames = []
            st.session_state.turn_directions = []
            
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    break
                
                # Skip frames based on speed setting
                if frame_count % skip_frames != 0:
                    frame_count += 1
                    continue
                
                # Resize for faster processing
                resized_frame = cv2.resize(frame, (640, 480))
                
                # Process frame with lane detection
                output_frame, turn_direction, lane_center, confidence = detector.process_frame(resized_frame)
                
                # Add text overlay
                font = cv2.FONT_HERSHEY_SIMPLEX
                
                # Turn direction
                direction_color = (0, 255, 0)  # Green default
                if "LEFT" in turn_direction:
                    direction_color = (0, 0, 255)  # Red for left
                elif "RIGHT" in turn_direction:
                    direction_color = (255, 0, 0)  # Blue for right
                
                cv2.putText(output_frame, f"Direction: {turn_direction}", 
                           (20, 40), font, 1.2, direction_color, 2)
                cv2.putText(output_frame, f"Confidence: {confidence:.2f}", 
                           (20, 80), font, 0.8, (255, 255, 255), 2)
                cv2.putText(output_frame, f"Frame: {frame_count}", 
                           (20, 120), font, 0.8, (255, 255, 255), 2)
                
                # Store frames for later writing
                video_frames.append(output_frame)
                
                # Convert BGR to RGB for display
                output_rgb = cv2.cvtColor(output_frame, cv2.COLOR_BGR2RGB)
                
                st.session_state.processed_frames.append(output_rgb)
                st.session_state.turn_directions.append(turn_direction)
                
                frame_count += 1
                progress = min(frame_count / total_frames, 1.0)
                progress_bar.progress(progress)
            
            # Write video after all frames are collected
            if video_frames:
                try:
                    # Try to create video with different codecs/formats
                    success = False
                    
                    # Try MP4 with H264
                    try:
                        fourcc = cv2.VideoWriter_fourcc(*'H264')
                        out = cv2.VideoWriter(output_video_path, fourcc, max(fps, 30), (640, 480))
                        if out.isOpened():
                            for frame in video_frames:
                                out.write(frame)
                            out.release()
                            success = os.path.getsize(output_video_path) > 1000
                            if success:
                                st.sidebar.success("✅ MP4 video created!")
                    except:
                        pass
                    
                    # Fallback: Try MJPEG with AVI
                    if not success:
                        avi_path = output_video_path.replace('.mp4', '.avi')
                        fourcc = cv2.VideoWriter_fourcc(*'MJPG')
                        out = cv2.VideoWriter(avi_path, fourcc, max(fps, 30), (640, 480))
                        if out.isOpened():
                            for frame in video_frames:
                                out.write(frame)
                            out.release()
                            output_video_path = avi_path
                            st.sidebar.success("✅ AVI video created!")
                
                except Exception as e:
                    st.sidebar.error(f"❌ Error creating video: {str(e)}")
            
            # Store in session state for persistence across button clicks
            st.session_state.output_video_path = output_video_path
            st.sidebar.success(f"✅ Processing complete! {len(st.session_state.processed_frames)} frames processed")
        
        # Display results using session state data
        if st.session_state.processed_frames and st.session_state.turn_directions:
            # Display processed video in player
            st.subheader("📹 Processed Video with Lane Detection")
            
            if st.session_state.output_video_path and os.path.exists(st.session_state.output_video_path) and os.path.getsize(st.session_state.output_video_path) > 1000:
                try:
                    # Read video file
                    with open(st.session_state.output_video_path, "rb") as video_file:
                        video_bytes = video_file.read()
                    
                    # Determine MIME type based on file extension
                    if st.session_state.output_video_path.endswith('.mp4'):
                        mime_type = "video/mp4"
                    else:
                        mime_type = "video/x-msvideo"
                    
                    # Display video
                    st.video(video_bytes, format=mime_type)
                    
                    st.success("✅ Video is ready to play!")
                    
                except Exception as e:
                    st.error(f"❌ Error displaying video: {str(e)}")
            else:
                st.warning("⚠️ Video file not created properly")
            
            # Display frames grid and statistics
            if st.session_state.processed_frames:
                st.subheader("📊 Frame Analysis")
                
                # Statistics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Frames", len(st.session_state.processed_frames))
                with col2:
                    st.metric("Straight", st.session_state.turn_directions.count("STRAIGHT"))
                with col3:
                    st.metric("Turn Left", st.session_state.turn_directions.count("TURN LEFT"))
                with col4:
                    st.metric("Turn Right", st.session_state.turn_directions.count("TURN RIGHT"))
                
                # Real-time playback streaming section
                st.subheader("▶️ Real-time Playback Streaming")
                
                col_stream1, col_stream2, col_stream3 = st.columns(3)
                
                with col_stream1:
                    st.info("📡 **Streaming Rate:** 24fps")
                
                with col_stream2:
                    start_frame_idx = st.number_input("Start Frame", 0, len(st.session_state.processed_frames)-1, 0)
                
                with col_stream3:
                    end_frame_idx = st.number_input("End Frame", 0, len(st.session_state.processed_frames)-1, len(st.session_state.processed_frames)-1)
                
                # Playback controls
                col_btn1, col_btn2, col_btn3 = st.columns(3)
                
                playback_placeholder = st.empty()
                frame_display_placeholder = st.empty()
                direction_display_placeholder = st.empty()
                stats_placeholder = st.empty()
                
                with col_btn1:
                    if st.button("▶️ Stream Playback with Cloud Data", key="stream_btn"):
                        # Stream at fixed 24fps with accurate timing
                        fps_target = 24
                        frame_interval = 1.0 / fps_target  # ~0.0417 seconds per frame
                        
                        playback_placeholder.info("📡 Streaming frames at 24fps with real-time data to cloud...")
                        
                        # Counters with thread lock
                        frames_sent = [0]  # Use list to allow modification in thread
                        frames_failed = [0]  # Use list for thread safety
                        lock = threading.Lock()
                        
                        def send_api_data(direction_val, dir_code, frame_num):
                            """Send API data in background thread - non-blocking"""
                            try:
                                payload = {
                                    "turn_direction": direction_val,
                                    "direction_code": dir_code,
                                    "confidence": 0.9,
                                    "frame": frame_num,
                                    "timestamp": datetime.now().isoformat()
                                }
                                
                                response = requests.post(
                                    f"{api_url}/api/direction/update",
                                    json=payload,
                                    timeout=0.5,
                                    headers={"Content-Type": "application/json"}
                                )
                                
                                with lock:
                                    if response.status_code == 200:
                                        frames_sent[0] += 1
                                    else:
                                        frames_failed[0] += 1
                            except Exception as e:
                                with lock:
                                    frames_failed[0] += 1
                        
                        start_time = time.time()
                        frame_times = []
                        
                        for idx in range(start_frame_idx, end_frame_idx + 1):
                            loop_start = time.time()
                            
                            # Display frame
                            frame_display_placeholder.image(st.session_state.processed_frames[idx], use_container_width=True)
                            
                            # Get direction
                            direction = st.session_state.turn_directions[idx]
                            direction_emoji = "⬅️" if "LEFT" in direction else ("➡️" if "RIGHT" in direction else "↑")
                            
                            direction_display_placeholder.markdown(f"""
                            ### Frame {idx + 1}/{len(st.session_state.processed_frames)}
                            **Direction:** {direction_emoji} {direction}
                            """)
                            
                            # Send data to cloud in background thread (non-blocking)
                            if send_to_cloud:
                                # Convert direction to code
                                if "LEFT" in direction:
                                    dir_code = -1
                                elif "RIGHT" in direction:
                                    dir_code = 1
                                else:
                                    dir_code = 0
                                
                                # Launch thread to send API data without blocking
                                thread = threading.Thread(
                                    target=send_api_data,
                                    args=(direction, dir_code, idx + 1),
                                    daemon=True
                                )
                                thread.start()
                            
                            # Calculate elapsed time and sleep to maintain 24fps
                            elapsed = time.time() - loop_start
                            sleep_time = max(0, frame_interval - elapsed)
                            
                            if sleep_time > 0:
                                time.sleep(sleep_time)
                            
                            frame_times.append(time.time() - loop_start)
                            
                            # Update stats with actual FPS
                            actual_fps = len(frame_times) / (time.time() - start_time) if (time.time() - start_time) > 0 else 0
                            stats_placeholder.info(f"📤 Sent: {frames_sent[0]} | ❌ Failed: {frames_failed[0]} | ⏱️ FPS: {actual_fps:.1f}")
                        
                        total_time = time.time() - start_time
                        actual_fps = len(frame_times) / total_time if total_time > 0 else 0
                        playback_placeholder.success(f"✅ Playback complete! Sent {frames_sent[0]} frames at {actual_fps:.1f} fps")
                
                with col_btn2:
                    if st.button("🎯 Send Current Frame", key="send_current_btn"):
                        frame_idx = st.session_state.get("frame_slider", 0)
                        direction = st.session_state.turn_directions[frame_idx]
                        
                        if send_to_cloud:
                            try:
                                if "LEFT" in direction:
                                    dir_code = -1
                                elif "RIGHT" in direction:
                                    dir_code = 1
                                else:
                                    dir_code = 0
                                
                                payload = {
                                    "turn_direction": direction,
                                    "direction_code": dir_code,
                                    "confidence": 0.9,
                                    "frame": frame_idx + 1
                                }
                                
                                response = requests.post(
                                    f"{api_url}/api/direction/update",
                                    json=payload,
                                    timeout=5,
                                    headers={"Content-Type": "application/json"}
                                )
                                
                                if response.status_code == 200:
                                    st.success(f"✅ Sent frame {frame_idx + 1} to cloud")
                                else:
                                    st.error(f"❌ Failed: {response.status_code}")
                            except Exception as e:
                                st.error(f"❌ Error: {str(e)}")
                
                with col_btn3:
                    if st.button("📊 Stream All Frames (24fps)", key="stream_all_btn"):
                        fps_target = 24
                        frame_interval = 1.0 / fps_target
                        
                        frames_sent = [0]
                        frames_failed = [0]
                        lock = threading.Lock()
                        progress = st.progress(0)
                        frame_times = []
                        start_time = time.time()
                        
                        def send_api_data_all(direction_val, dir_code, frame_num):
                            """Send API data in background thread - non-blocking"""
                            try:
                                payload = {
                                    "turn_direction": direction_val,
                                    "direction_code": dir_code,
                                    "confidence": 0.9,
                                    "frame": frame_num
                                }
                                
                                response = requests.post(
                                    f"{api_url}/api/direction/update",
                                    json=payload,
                                    timeout=0.5,
                                    headers={"Content-Type": "application/json"}
                                )
                                
                                with lock:
                                    if response.status_code == 200:
                                        frames_sent[0] += 1
                                    else:
                                        frames_failed[0] += 1
                            except Exception as e:
                                with lock:
                                    frames_failed[0] += 1
                        
                        for idx, direction in enumerate(st.session_state.turn_directions):
                            loop_start = time.time()
                            
                            if send_to_cloud:
                                # Convert direction to code
                                if "LEFT" in direction:
                                    dir_code = -1
                                elif "RIGHT" in direction:
                                    dir_code = 1
                                else:
                                    dir_code = 0
                                
                                # Launch thread to send API data without blocking
                                thread = threading.Thread(
                                    target=send_api_data_all,
                                    args=(direction, dir_code, idx + 1),
                                    daemon=True
                                )
                                thread.start()
                            
                            # Maintain 24fps timing
                            elapsed = time.time() - loop_start
                            sleep_time = max(0, frame_interval - elapsed)
                            if sleep_time > 0:
                                time.sleep(sleep_time)
                            
                            frame_times.append(time.time() - loop_start)
                            progress.progress((idx + 1) / len(st.session_state.turn_directions))
                        
                        total_time = time.time() - start_time
                        actual_fps = len(frame_times) / total_time if total_time > 0 else 0
                        st.success(f"✅ Streamed {frames_sent[0]}/{len(st.session_state.turn_directions)} frames at {actual_fps:.1f} fps!")
                
                # Manual frame navigation
                st.divider()
                st.subheader("🎬 Manual Frame Navigation")
                frame_idx = st.slider("Navigate frames", 0, len(st.session_state.processed_frames)-1, 0, key="frame_slider")
                
                col_left, col_right = st.columns([2, 1])
                
                with col_left:
                    st.image(st.session_state.processed_frames[frame_idx], use_container_width=True)
                
                with col_right:
                    direction = st.session_state.turn_directions[frame_idx]
                    direction_emoji = "⬅️" if "LEFT" in direction else ("➡️" if "RIGHT" in direction else "↑")
                    st.markdown(f"""
                    ### Frame {frame_idx + 1}/{len(st.session_state.processed_frames)}
                    
                    **Direction:** {direction_emoji}
                    
                    {direction}
                    """)
                
                # Cloud Status Panel
                if send_to_cloud:
                    st.divider()
                    st.subheader("☁️ Cloud Streaming Status")
                    
                    col_status1, col_status2 = st.columns(2)
                    
                    with col_status1:
                        if st.button("🔄 Check Cloud Status"):
                            try:
                                response = requests.get(f"{api_url}/api/stream/status", timeout=5)
                                if response.status_code == 200:
                                    status = response.json()
                                    st.json(status)
                                else:
                                    st.error("❌ Could not connect to cloud server")
                            except Exception as e:
                                st.error(f"❌ Error: {str(e)}")
                    
                    with col_status2:
                        st.info(f"""
                        **API URL:** {api_url}
                        
                        **Direction Codes:**
                        - -1 = TURN LEFT
                        - 0 = STRAIGHT  
                        - 1 = TURN RIGHT
                        
                        Arduino can read from:
                        `{api_url}/api/direction/latest`
                        """)
                
                # Download results
                st.sidebar.header("💾 Download")
                
                # Download processed video
                if st.session_state.output_video_path and os.path.exists(st.session_state.output_video_path):
                    with open(st.session_state.output_video_path, "rb") as f:
                        video_data = f.read()
                    
                    if st.session_state.output_video_path.endswith('.mp4'):
                        file_name = "lane_detection_output.mp4"
                        mime_type = "video/mp4"
                        label = "📹 Download Video (MP4)"
                    else:
                        file_name = "lane_detection_output.avi"
                        mime_type = "video/x-msvideo"
                        label = "📹 Download Video (AVI)"
                    
                    st.sidebar.download_button(
                        label=label,
                        data=video_data,
                        file_name=file_name,
                        mime=mime_type
                    )
                
                # Download results summary
                if st.sidebar.button("📥 Download Results Summary"):
                    summary = f"""
                    Lane Detection Results
                    ======================
                    
                    Total Frames Processed: {len(st.session_state.processed_frames)}
                    Video Resolution: {st.session_state.processed_frames[0].shape}
                    FPS: {fps}
                    
                    Turn Direction Summary:
                    - STRAIGHT: {st.session_state.turn_directions.count("STRAIGHT")} frames
                    - TURN LEFT: {st.session_state.turn_directions.count("TURN LEFT")} frames
                    - TURN RIGHT: {st.session_state.turn_directions.count("TURN RIGHT")} frames
                    
                    Ratio:
                    - Straight: {st.session_state.turn_directions.count("STRAIGHT")/len(st.session_state.turn_directions)*100:.1f}%
                    - Left: {st.session_state.turn_directions.count("TURN LEFT")/len(st.session_state.turn_directions)*100:.1f}%
                    - Right: {st.session_state.turn_directions.count("TURN RIGHT")/len(st.session_state.turn_directions)*100:.1f}%
                    """
                    st.download_button(
                        label="Download Summary",
                        data=summary,
                        file_name="lane_detection_results.txt",
                        mime="text/plain"
                    )
            
            cap.release()
            os.unlink(temp_video_path)
else:
    st.info("👈 Please upload a video file to get started!")
    st.markdown("""
    ### How it works:
    1. **Upload** your video file
    2. **Adjust** sensitivity settings
    3. **Process** the video
    4. **View** the results with lane detection and turn guidance
    
    ### Features:
    - Real-time lane detection using Hough Line Transform
    - Turn direction guidance (LEFT, RIGHT, STRAIGHT)
    - Confidence scoring for each frame
    - Frame-by-frame navigation
    - Results summary download
    """)
