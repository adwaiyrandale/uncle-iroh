"use client";

import { useState } from "react";
import Link from "next/link";
import { BookOpen, MessageCircle, Plus, Upload, CheckCircle, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

type UploadState = "idle" | "uploading" | "processing" | "done" | "error";

export default function AddBookPage() {
  const [dragActive, setDragActive] = useState(false);
  const [uploadState, setUploadState] = useState<UploadState>("idle");
  const [file, setFile] = useState<File | null>(null);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const droppedFile = e.dataTransfer.files[0];
      if (droppedFile.name.endsWith(".epub")) {
        setFile(droppedFile);
        startUpload(droppedFile);
      }
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0];
      if (selectedFile.name.endsWith(".epub")) {
        setFile(selectedFile);
        startUpload(selectedFile);
      }
    }
  };

  const startUpload = async (epubFile: File) => {
    setUploadState("uploading");
    
    // Simulate upload
    await new Promise((r) => setTimeout(r, 1000));
    
    setUploadState("processing");
    
    // Simulate processing
    await new Promise((r) => setTimeout(r, 2000));
    
    setUploadState("done");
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
        <div className="max-w-xl mx-auto">
          <h2 className="text-2xl font-bold mb-2">Add a Book</h2>
          <p className="text-muted-foreground mb-8">
            Upload an EPUB file to add its wisdom to your library
          </p>

          {uploadState === "done" ? (
            <Card>
              <CardContent className="p-8 text-center">
                <CheckCircle className="w-16 h-16 mx-auto mb-4 text-green-500" />
                <h3 className="text-xl font-semibold mb-2">Book Added!</h3>
                <p className="text-muted-foreground mb-4">
                  {file?.name} has been processed and added to your library
                </p>
                <div className="flex gap-2 justify-center">
                  <Link href="/library">
                    <Button variant="outline">View Library</Button>
                  </Link>
                  <Link href="/">
                    <Button>Ask a Question</Button>
                  </Link>
                </div>
              </CardContent>
            </Card>
          ) : (
            <div
              className={`border-2 border-dashed rounded-lg p-12 text-center transition-colors ${
                dragActive
                  ? "border-primary bg-primary/10"
                  : "border-border hover:border-primary/50"
              }`}
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
            >
              {uploadState === "uploading" || uploadState === "processing" ? (
                <>
                  <Loader2 className="w-12 h-12 mx-auto mb-4 animate-spin text-primary" />
                  <p className="font-medium mb-1">
                    {uploadState === "uploading" ? "Uploading..." : "Processing..."}
                  </p>
                  <p className="text-sm text-muted-foreground">
                    {file?.name}
                  </p>
                </>
              ) : (
                <>
                  <Upload className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
                  <p className="font-medium mb-1">
                    Drag and drop your EPUB here
                  </p>
                  <p className="text-sm text-muted-foreground mb-4">
                    or click to browse
                  </p>
                  <input
                    type="file"
                    accept=".epub"
                    onChange={handleFileChange}
                    className="hidden"
                    id="epub-upload"
                  />
                  <label htmlFor="epub-upload">
                    <Button asChild variant="outline">
                      <span>Select EPUB</span>
                    </Button>
                  </label>
                </>
              )}
            </div>
          )}

          {/* Sample Books */}
          <div className="mt-12">
            <h3 className="font-semibold mb-4">Suggested Books</h3>
            <div className="space-y-2">
              {[
                "Musashi - Eiji Yoshikawa",
                "The Book of Five Rings - Miyamoto Musashi",
                "The 48 Laws of Power - Robert Greene",
                "12 Rules for Life - Jordan Peterson",
                "Meditations - Marcus Aurelius",
                "The Art of War - Sun Tzu",
              ].map((book) => (
                <p key={book} className="text-sm text-muted-foreground">
                  {book}
                </p>
              ))}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
