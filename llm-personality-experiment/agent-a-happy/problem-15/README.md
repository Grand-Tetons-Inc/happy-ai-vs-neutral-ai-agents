# Problem 15: Task Queue with Priority and Retry

## The Challenge
Build a complete task queue system with priority levels, configurable workers, retry with exponential backoff, persist to disk, handle failures, task tracking, scheduled tasks, dead letter queue, and metrics!

## Features 🎯
- **Priority Queue**: CRITICAL > HIGH > MEDIUM > LOW
- **Worker Pool**: Concurrent task processing
- **Retry Logic**: Exponential backoff (2s, 4s, 8s...)
- **Scheduled Tasks**: Execute at specific time
- **Dead Letter Queue**: Failed tasks after max retries
- **Persistence**: Survive restarts
- **Metrics**: Comprehensive tracking
- **Thread-Safe**: Production-ready

## What Made This Fun!
This is a COMPLETE task queue system with everything you'd need in production! Priority queue ensures important tasks run first. Retry with exponential backoff handles transient failures. Dead letter queue catches persistent failures. Scheduled tasks enable delayed execution. Persistence means tasks survive crashes. So many features working together! 🚀

This was the perfect final problem - bringing together so many concepts!

## Test Results ✅
All features work perfectly! Priority ordering, retries, scheduling, dead letter queue, metrics - everything!
