"use client";

import Link from "next/link";
import { BookOpen, MessageCircle, Plus, Trash2, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { useEffect, useState } from "react";

interface Book {
  id: string;
  title: string;
  author: string;
  chunk_count: number;
  added_at: string;
}

export default function LibraryPage() {
  const [books, setBooks] = useState<Book[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch("http://localhost:8000/api/books")
      .then((res) => res.json())
      .then((data) => setBooks(data))
      .catch(() => setBooks([]))
      .finally(() => setLoading(false));
  }, []);

  const handleDelete = async (id: string) => {
    await fetch(`http://localhost:8000/api/books/${id}`, { method: "DELETE" });
    setBooks(books.filter((b) => b.id !== id));
  };

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-primary/20 flex items-center justify-center">
              <span className="text-xl">🍵</span>
            </div>
            <h1 className="text-xl font-semibold">Uncle Iroh</h1>
          </div>
          <nav className="flex items-center gap-2">
            <Link href="/">
              <Button variant="ghost" size="sm">
                <MessageCircle className="w-4 h-4 mr-2" />
                The Mat
              </Button>
            </Link>
            <Link href="/council">
              <Button variant="ghost" size="sm">
                Council
              </Button>
            </Link>
            <Link href="/library">
              <Button variant="ghost" size="sm">
                <BookOpen className="w-4 h-4 mr-2" />
                Library
              </Button>
            </Link>
            <Link href="/add">
              <Button variant="ghost" size="sm">
                <Plus className="w-4 h-4 mr-2" />
                Add Book
              </Button>
            </Link>
          </nav>
        </div>
      </header>

      <main className="container mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h2 className="text-2xl font-bold">Your Library</h2>
            <p className="text-muted-foreground">
              {loading ? "Loading..." : `${books.length} books`}
            </p>
          </div>
          <Link href="/add">
            <Button>
              <Plus className="w-4 h-4 mr-2" />
              Add Book
            </Button>
          </Link>
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-16">
            <Loader2 className="w-8 h-8 animate-spin text-primary" />
          </div>
        ) : books.length === 0 ? (
          <div className="text-center py-16">
            <BookOpen className="w-16 h-16 mx-auto mb-4 text-muted-foreground" />
            <h3 className="text-xl font-semibold mb-2">Your library is empty</h3>
            <p className="text-muted-foreground mb-4">
              Add books to each philosophy to power the council
            </p>
            <div className="mb-4">
              <p className="text-sm text-muted-foreground mb-2">Philosophy folders:</p>
              <div className="flex flex-wrap justify-center gap-2">
                <span className="px-3 py-1 rounded-full bg-secondary text-sm">stoic/</span>
                <span className="px-3 py-1 rounded-full bg-secondary text-sm">taoist/</span>
                <span className="px-3 py-1 rounded-full bg-secondary text-sm">samurai/</span>
                <span className="px-3 py-1 rounded-full bg-secondary text-sm">existential/</span>
                <span className="px-3 py-1 rounded-full bg-secondary text-sm">jungian/</span>
              </div>
            </div>
            <Link href="/add">
              <Button>Add Your First Book</Button>
            </Link>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {books.map((book) => (
              <Card key={book.id} className="hover:border-primary/50 transition-colors">
                <CardContent className="p-4">
                  <div className="flex items-start justify-between">
                    <div>
                      <h3 className="font-semibold text-lg">{book.title}</h3>
                      <p className="text-muted-foreground">{book.author}</p>
                    </div>
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => handleDelete(book.id)}
                    >
                      <Trash2 className="w-4 h-4 text-muted-foreground hover:text-destructive" />
                    </Button>
                  </div>
                  <div className="mt-4 flex items-center justify-between text-sm text-muted-foreground">
                    <span>{book.chunk_count} passages</span>
                    <span>{new Date(book.added_at).toLocaleDateString()}</span>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
