# Frontend navigation

The primary links are Home, My Farm, Market and Ask AI. The mobile More disclosure opens Leaf screening, Selling simulator, Weather and crop risk, and Research and schemes. Desktop exposes the same secondary links in the sidebar. Escape closes the mobile disclosure and returns focus to its trigger. On page navigation, focus moves to the main region and browser history follows the hash.

Existing hashes remain valid. The home route continues to use `#overview`. The feature hashes are `#farm`, `#market`, `#assistant`, `#disease`, `#selling`, `#weather` and `#knowledge`. Unknown hashes fall back to Home. Previously opened panels stay mounted in memory to preserve public forms and the current assistant turn.

Authenticated context is held in the current tab, and is never appended to URLs, browser storage or shared links. Farm shortcuts validate scope with the API before opening a cycle task. Session expiry or logout clears the owner context and remounts the protected workspace. A cross-tab logout signal contains no account data.
