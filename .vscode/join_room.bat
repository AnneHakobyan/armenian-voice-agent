docker run --rm -it ^
  --network host ^
  livekit/livekit-cli join-room ^
  --url ws://localhost:7880 ^
  --api-key devkey ^
  --api-secret devsecret ^
  --room test-room ^
  --identity test-user ^
  --publish-demo