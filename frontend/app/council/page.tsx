"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { BookOpen, MessageCircle, Plus, Users, Loader2, Send, ChevronDown, ChevronUp, Eye } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

interface PhilosopherPosition {
  Stoic?: string;
  Taoist?: string;
  Samurai?: string;
  Existential?: string;
  Jungian?: string;
}

interface DebateRound {
  round: number;
  [key: string]: any;
}

interface Summary {
  consensus?: string;
  disagreement?: string;
  key_insight?: string;
}

const PHILOSOPHER_CONFIG = {
  Stoic: { emoji: "🪨", color: "stoic-border" },
  Taoist: { emoji: "🌊", color: "taoist-border" },
  Samurai: { emoji: "⚔️", color: "samurai-border" },
  Existential: { emoji: "🔥", color: "existential-border" },
  Jungian: { emoji: "🔮", color: "jungian-border" },
};

export default function CouncilPage() {
  const [question, setQuestion] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [positions, setPositions] = useState<PhilosopherPosition>({});
  const [debate, setDebate] = useState<DebateRound[]>([]);
  const [summary, setSummary] = useState<Summary>({});
  const [finalAnswer, setFinalAnswer] = useState("");
  const [expandedRound, setExpandedRound] = useState<number | null>(0);
  const [hasAsked, setHasAsked] = useState(false);
  const [debugInfo, setDebugInfo] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim() || isLoading) return;

    setIsLoading(true);
    setHasAsked(true);
    setPositions({});
    setDebate([]);
    setSummary({});
    setFinalAnswer("");
    setDebugInfo("");

    try {
      const response = await fetch("http://localhost:8000/api/council", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: question, mode: "debate" }),
      });

      const data = await response.json();
      console.log("API Response:", data);
      setDebugInfo(JSON.stringify(data, null, 2));
      
      // Set positions from debate
      if (data.debate && data.debate.length > 0) {
        setDebate(data.debate);
        // Get all positions from all rounds
        const allPositions: PhilosopherPosition = {};
        data.debate.forEach((round: DebateRound) => {
          Object.keys(round).forEach((key) => {
            if (key !== "round" && round[key] && !allPositions[key]) {
              allPositions[key] = round[key];
            }
          });
        });
        setPositions(allPositions);
      }
      
      if (data.summary) setSummary(data.summary);
      setFinalAnswer(data.answer || "");
    } catch (error) {
      console.error("Error:", error);
      setDebugInfo("Error: " + error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen relative">
      {/* Header */}
      <header className="border-b border-border/30 backdrop-blur-md sticky top-0 z-50 bg-background/80">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-primary/20 flex items-center justify-center">
              <span className="text-xl">🍵</span>
            </div>
            <div>
              <h1 className="text-xl font-semibold">The Council</h1>
              <p className="text-xs text-muted-foreground/70">Watch the debate unfold</p>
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

      <main className="container mx-auto px-4 py-8 relative z-10">
        <div className="max-w-4xl mx-auto">
          {/* Question Input */}
          <Card className="card-serenity mb-8">
            <div className="p-5">
              <form onSubmit={handleSubmit} className="flex gap-2">
                <input
                  type="text"
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  placeholder="Ask the council about life, purpose, discipline..."
                  className="flex-1 input-serenity bg-background/50 border border-border/50 rounded-xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-primary/30"
                  disabled={isLoading}
                />
                <Button type="submit" disabled={isLoading || !question.trim()} className="btn-glow rounded-xl px-5">
                  {isLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
                </Button>
              </form>
            </div>
          </Card>

          {/* Debug Info */}
          {debugInfo && (
            <div className="mb-4 p-2 bg-red-900/20 border border-red-500/30 rounded text-xs font-mono text-red-400 overflow-auto max-h-32">
              {debugInfo}
            </div>
          )}

          {/* Loading State */}
          {isLoading && (
            <div className="text-center py-16 animate-fade-in">
              <Loader2 className="w-10 h-10 mx-auto mb-4 animate-spin text-primary" />
              <p className="text-muted-foreground">The council is deliberating...</p>
              <p className="text-sm text-muted-foreground/60 mt-2">
                Philosophers are examining the question from their traditions
              </p>
            </div>
          )}

          {/* Results */}
          {!isLoading && hasAsked && (
            <>
              {/* Philosophers Panel - Always show if we have positions */}
              {Object.keys(positions).length > 0 && (
                <div className="mb-8 animate-fade-in">
                  <h2 className="text-lg font-semibold mb-4 text-muted-foreground/80 flex items-center gap-2">
                    <Eye className="w-5 h-5" />
                    The Philosophers Speak
                  </h2>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {Object.entries(positions).map(([philosopher, position]) => (
                      <Card 
                        key={philosopher} 
                        className={`card-serenity border-l-4 ${PHILOSOPHER_CONFIG[philosopher as keyof typeof PHILOSOPHER_CONFIG]?.color || 'border-l-primary'}`}
                      >
                        <div className="p-4">
                          <h3 className="text-sm font-medium flex items-center gap-2 mb-2">
                            <span>{PHILOSOPHER_CONFIG[philosopher as keyof typeof PHILOSOPHER_CONFIG]?.emoji}</span>
                            {philosopher}
                          </h3>
                          <p className="text-sm text-muted-foreground leading-relaxed">{position}</p>
                        </div>
                      </Card>
                    ))}
                  </div>
                </div>
              )}

              {/* Debate Rounds */}
              {debate.length > 1 && (
                <div className="mb-8 animate-fade-in" style={{ animationDelay: '0.1s' }}>
                  <h2 className="text-lg font-semibold mb-4 text-muted-foreground/80">Debate Rounds</h2>
                  <div className="space-y-2">
                    {debate.slice(1).map((round, i) => (
                      <Card key={i} className="card-serenity overflow-hidden">
                        <div 
                          className="p-3 cursor-pointer hover:bg-card/50 transition-colors flex items-center justify-between"
                          onClick={() => setExpandedRound(expandedRound === i ? null : i)}
                        >
                          <span className="text-sm font-medium">Round {round.round}</span>
                          {expandedRound === i ? (
                            <ChevronUp className="w-4 h-4 text-muted-foreground" />
                          ) : (
                            <ChevronDown className="w-4 h-4 text-muted-foreground" />
                          )}
                        </div>
                        {expandedRound === i && (
                          <div className="px-4 pb-4 grid grid-cols-1 md:grid-cols-2 gap-3">
                            {Object.entries(round).map(([key, value]) => {
                              if (key === "round" || !value) return null;
                              return (
                                <div 
                                  key={key} 
                                  className={`p-3 rounded-lg bg-card/50 border-l-2 ${PHILOSOPHER_CONFIG[key as keyof typeof PHILOSOPHER_CONFIG]?.color || 'border-l-primary'}`}
                                >
                                  <p className="text-xs font-medium mb-1">
                                    {PHILOSOPHER_CONFIG[key as keyof typeof PHILOSOPHER_CONFIG]?.emoji} {key}
                                  </p>
                                  <p className="text-xs text-muted-foreground">{value}</p>
                                </div>
                              );
                            })}
                          </div>
                        )}
                      </Card>
                    ))}
                  </div>
                </div>
              )}

              {/* Summary */}
              {summary.consensus && (
                <Card className="card-serenity mb-8 border-primary/20 animate-fade-in" style={{ animationDelay: '0.2s' }}>
                  <div className="p-5 space-y-4">
                    <h3 className="text-sm font-medium text-muted-foreground/80">Moderator's Summary</h3>
                    {summary.consensus && (
                      <div>
                        <p className="text-xs font-medium text-green-500/80 mb-1">Consensus</p>
                        <p className="text-sm text-muted-foreground">{summary.consensus}</p>
                      </div>
                    )}
                    {summary.disagreement && (
                      <div>
                        <p className="text-xs font-medium text-orange-500/80 mb-1">Disagreement</p>
                        <p className="text-sm text-muted-foreground">{summary.disagreement}</p>
                      </div>
                    )}
                    {summary.key_insight && (
                      <div>
                        <p className="text-xs font-medium text-primary/80 mb-1">Key Insight</p>
                        <p className="text-sm text-muted-foreground">{summary.key_insight}</p>
                      </div>
                    )}
                  </div>
                </Card>
              )}

              {/* Final Answer */}
              {finalAnswer && (
                <Card className="card-serenity border-primary/30 bg-primary/5 animate-fade-in" style={{ animationDelay: '0.3s' }}>
                  <div className="p-6">
                    <h3 className="text-lg font-medium flex items-center gap-2 mb-4">
                      <span>🍵</span>
                      Uncle Iroh's Wisdom
                    </h3>
                    <p className="text-lg leading-relaxed">{finalAnswer}</p>
                  </div>
                </Card>
              )}
            </>
          )}

          {/* Empty State */}
          {!hasAsked && !isLoading && (
            <div className="text-center py-20 animate-fade-in">
              <Users className="w-20 h-20 mx-auto mb-6 text-muted-foreground/30" />
              <h3 className="text-xl font-semibold mb-3">The Philosophical Council</h3>
              <p className="text-muted-foreground max-w-md mx-auto">
                Submit a question to hear from Stoic, Taoist, Samurai, Existential, 
                and Jungian perspectives. Then watch them debate and reach a synthesis.
              </p>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
