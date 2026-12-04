# Exercise #9: Watch Party 5: Live Wire

10 points

**DUE: Friday, December 11 by 5:00pm**

### Instructions

Re-implement the Watch Party single page application from Exercise 8, this time moving your connections to send and receive chat messages to use [WebSockets](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API). All other API routes like long/logout and room creation can remain standard HTTP endpoints.

We will also move to [securing passwords securely](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) with Argon2id.

Finally we will make some changes to make conversations a bit more interactive:
- Messages can be replies to other messages and show up as such
- Users can leave Slack-style emoji reactions to messages as well
Those will require coordinated changes to the data model, API endpoints, and user interface

### Rubric
- Implement all the behaviors of Exercise 8
- Modify the Flask API server to store and check passwords with Argon2id
- Modify the Flask API server to to send and receive information about messages (including reactions and replies) via WebSockets
- Modify the UI to get and post data about messages via WebSockets
- Set up and tear down WebSocket connections for a room with a UseEffect hook
- Modify the messages table so that a message may have a parent message that it replies to
- Create a new Reactions table to hold emoji reactions users have to messages. Users can have as many unique reactions as they want to a message, up to once per reaction per message. You may support as few as 5 different emoji (e.g. a user might react 👍👎😂😭🫖, but not 👍👍).
- Hovering over or clicking on a message in the chat room shows a panel to leave a reply or an emoji reaction to it. Clicking elsewhere on the page clears this selection.
- Emoji reactions appear below or alongside messages. Hovering over or clicking on them lists the names of who left each reacion.
- Replies display in chronological order like any other message. Replies have a small link or icon that highlights and scrolls the chat window to the message they are a reply to. Messages that have replies have a small link or icon that includes the number of direct replies to them, that highlights those replies when clicked.
