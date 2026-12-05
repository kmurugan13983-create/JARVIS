#!/data/data/com.termux/files/usr/bin/bash
mkdir -p ~/.shortcuts
cat << 'RUN' > ~/.shortcuts/Jarvis_AI
#!/data/data/com.termux/files/usr/bin/bash
cd ~/JARVIS
pkill -f jarvis_core_server.py 2>/dev/null || true
nohup python3 server/jarvis_core_server.py > data/server.log 2>&1 &
for i in $(seq 1 30); do
  if curl -s http://127.0.0.1:8765/status >/dev/null 2>&1; then
    break
  fi
  sleep 0.2
done
termux-open http://127.0.0.1:8765/app 2>/dev/null || true
RUN
chmod +x ~/.shortcuts/Jarvis_AI
termux-open https://play.google.com/store 2>/dev/null || true
