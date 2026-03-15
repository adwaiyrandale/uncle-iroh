"use client";

import { useState, useRef, useEffect } from "react";
import Link from "next/link";
import { BookOpen, MessageCircle, Plus, Users, Loader2, Send } from "lucide-react";
import { Button } from "@/components/ui/button";

interface Message {
  role: "user" | "assistant";
  content: string;
}

export default function Home() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [mode, setMode] = useState<"advice" | "debate">("advice");
  const [conversationId, setConversationId] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim() || isLoading) return;

    const userMessage = question;
    setQuestion("");
    setMessages((prev) => [...prev, { role: "user", content: userMessage }]);
    setIsLoading(true);

    try {
      const response = await fetch("http://localhost:8000/api/council", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: userMessage,
          conversation_id: conversationId,
          mode: mode,
        }),
      });

      const data = await response.json();
      
      if (!conversationId && data.conversation_id) {
        setConversationId(data.conversation_id);
      }

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer || "The council is considering your question...",
        },
      ]);
    } catch (error) {
      console.error("Error:", error);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "The council is having trouble convening. Please try again." },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const quickQuestions = [
    "How do I find purpose in life?",
    "How should I handle failure?",
    "What is the nature of discipline?",
    "How do I deal with fear?",
  ];

  return (
    <div className="min-h-screen relative">
      {/* Background is handled by globals.css */}
      
      {/* Header */}
      <header className="border-b border-border/30 backdrop-blur-md sticky top-0 z-50 bg-background/80">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-primary/20 flex items-center justify-center">
              <span className="text-xl">🍵</span>
            </div>
            <div>
              <h1 className="text-xl font-semibold tracking-tight">Uncle Iroh</h1>
              <p className="text-xs text-muted-foreground/70">Philosophical Council</p>
            </div>
          </div>
          <nav className="flex items-center gap-1">
            <Link href="/">
              <Button variant="ghost" size="sm" className="text-muted-foreground hover:text-foreground">
                <MessageCircle className="w-4 h-4 mr-2" />
                The Mat
              </Button>
            </Link>
            <Link href="/council">
              <Button variant="ghost" size="sm" className="text-muted-foreground hover:text-foreground">
                <Users className="w-4 h-4 mr-2" />
                Council
              </Button>
            </Link>
            <Link href="/library">
              <Button variant="ghost" size="sm" className="text-muted-foreground hover:text-foreground">
                <BookOpen className="w-4 h-4 mr-2" />
                Library
              </Button>
            </Link>
            <Link href="/add">
              <Button variant="ghost" size="sm" className="text-muted-foreground hover:text-foreground">
                <Plus className="w-4 h-4 mr-2" />
                Add Book
              </Button>
            </Link>
          </nav>
        </div>
      </header>

      {/* Mode Selector */}
      <div className="border-b border-border/20 bg-card/30 backdrop-blur-sm">
        <div className="container mx-auto px-4 py-3 flex items-center justify-center gap-4">
          <span className="text-sm text-muted-foreground">Mode:</span>
          <div className="flex gap-1 p-1 bg-background/50 rounded-lg">
            <Button
              variant={mode === "advice" ? "default" : "ghost"}
              size="sm"
              onClick={() => setMode("advice")}
              className={mode === "advice" ? "btn-glow" : ""}
            >
              Advice
            </Button>
            <Button
              variant={mode === "debate" ? "default" : "ghost"}
              size="sm"
              onClick={() => setMode("debate")}
              className={mode === "debate" ? "btn-glow" : ""}
            >
              Debate
            </Button>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8 relative z-10">
        <div className="max-w-2xl mx-auto">
          {/* Welcome */}
          {messages.length === 0 && (
            <div className="text-center mb-10 animate-fade-in">
              <h2 className="text-3xl font-bold mb-3 tracking-tight">Welcome to the Council</h2>
              <p className="text-muted-foreground mb-6 max-w-md mx-auto">
                Ask any question and the council of philosophers will debate it,
                synthesized into wisdom by Uncle Iroh.
              </p>
              <div className="flex justify-center gap-2 flex-wrap">
                {[
                  { name: "Stoic", emoji: "🪨" },
                  { name: "Taoist", emoji: "🌊" },
                  { name: "Samurai", emoji: "⚔️" },
                  { name: "Existential", emoji: "🔥" },
                  { name: "Jungian", emoji: "🔮" },
                ].map((p) => (
                  <span
                    key={p.name}
                    className="px-3 py-1.5 rounded-full bg-card/50 border border-border/30 text-sm backdrop-blur-sm"
                  >
                    {p.emoji} {p.name}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Messages */}
          <div className="space-y-4 mb-8">
            {messages.map((msg, i) => (
              <div
                key={i}
                className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"} animate-fade-in`}
              >
                <div
                  className={`max-w-[85%] rounded-xl p-4 ${
                    msg.role === "user"
                      ? "bg-primary text-primary-foreground"
                      : "card-serenity"
                  }`}
                >
                  {msg.role === "assistant" && (
                    <div className="flex items-center gap-2 mb-2 text-xs text-primary/80">
                      <Users className="w-3 h-3" />
                      <span>Uncle Iroh</span>
                    </div>
                  )}
                  <p className="whitespace-pre-wrap leading-relaxed">{msg.content}</p>
                </div>
              </div>
            ))}
            
            {isLoading && (
              <div className="flex justify-start animate-fade-in">
                <div className="card-serenity rounded-xl p-4">
                  <div className="flex items-center gap-3 text-primary/80">
                    <Loader2 className="w-4 h-4 animate-spin" />
                    <span className="text-sm">The council is deliberating...</span>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input */}
          <form onSubmit={handleSubmit} className="flex gap-2">
            <input
              type="text"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="What would you like to ask the council?"
              className="flex-1 input-serenity bg-background/50 border border-border/50 rounded-xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-primary/30"
              disabled={isLoading}
            />
            <Button type="submit" disabled={isLoading || !question.trim()} className="btn-glow rounded-xl px-5">
              <Send className="w-4 h-4" />
            </Button>
          </form>

          {/* Quick Questions */}
          {messages.length === 0 && (
            <div className="mt-8 text-center animate-fade-in" style={{ animationDelay: '0.2s' }}>
              <p className="text-sm text-muted-foreground mb-3">Try asking about:</p>
              <div className="flex flex-wrap justify-center gap-2">
                {quickQuestions.map((q) => (
                  <button
                    key={q}
                    onClick={() => setQuestion(q)}
                    className="text-sm px-4 py-2 rounded-full bg-card/40 border border-border/30 hover:bg-card/60 hover:border-primary/30 transition-all"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
