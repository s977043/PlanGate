export function deliver(events, send) {
  for (const event of events) send(event)
}
