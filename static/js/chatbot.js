(function () {
  window.ChatbotManager = {
    setLoading(isLoading) {
      const input = document.getElementById("chat-input");
      if (input) input.disabled = isLoading;
      const submit = document.querySelector("#chat-form button");
      if (submit) submit.disabled = isLoading;
    },

    addMessage(role, text) {
      const messages = document.getElementById("chat-messages");
      const row = document.createElement("div");
      row.className = "chat-row " + role;

      if (role === "assistant") {
        const avatar = document.createElement("span");
        avatar.className = "message-avatar";
        avatar.setAttribute("aria-hidden", "true");
        avatar.textContent = "S";
        row.appendChild(avatar);
      }

      const element = document.createElement("div");
      element.className = "chat-message " + role;
      element.textContent = text;
      row.appendChild(element);
      messages.appendChild(row);
      messages.scrollTop = messages.scrollHeight;
    },

    showTyping() {
      const messages = document.getElementById("chat-messages");
      if (document.getElementById("chat-typing")) return;
      const row = document.createElement("div");
      row.id = "chat-typing";
      row.className = "chat-row assistant";
      row.innerHTML =
        '<span class="message-avatar" aria-hidden="true">S</span>' +
        '<div class="typing-message"><span>Sahana is typing</span><i></i><i></i><i></i></div>';
      messages.appendChild(row);
      messages.scrollTop = messages.scrollHeight;
    },

    hideTyping() {
      const typing = document.getElementById("chat-typing");
      if (typing) typing.remove();
    },

    clear() {
      const messages = document.getElementById("chat-messages");
      messages.replaceChildren();
      this.addMessage(
        "assistant",
        "Hi, I’m Sahana. Ask me to find the closest shop, compare results, or explain route details."
      );
    },

    async send(message, shops, selectedShopId) {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message,
          shops,
          selected_shop_id: selectedShopId,
        }),
      });
      const payload = await response.json();
      if (!response.ok || !payload.success) {
        throw new Error(payload.error || "The AI service is unavailable");
      }
      return payload.message;
    },
  };
}());
