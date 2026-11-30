export type Role = 'reader' | 'researcher' | 'admin';
export type EditableRole = Exclude<Role, 'admin'>;

export interface Account {
  email: string;
  role: Role;
  genres: string[];
}

export interface Book {
  id: number;
  title: string;
  author: string;
  genre: string;
  language: string;
  year: number;
  description: string;
  url: string;
}

export interface BookDetail extends Book {
  source: string;
  license: string;
}

export interface BookPage {
  items: Book[];
  total: number;
  offset: number;
  limit: number;
}

export interface Overview {
  mode: 'demo' | 'research';
  books: number;
  authors: number;
  languages: number;
  genres: { genre: string; books: number }[];
}

export interface Suggestion {
  book: Book;
  matched_genre: string;
}

export interface ImportReport {
  id: string;
  sha256: string;
  source: string;
  license: string;
  created_at: number;
  quality: {
    status: 'published' | 'rejected';
    rows: number;
    imported: number;
    duplicates: number;
    invalid: number;
    issues: { line: number; message: string }[];
  };
}

export interface AdminOverview {
  readers: number;
  researchers: number;
  admins: number;
}

export interface AdminAccount {
  id: number;
  email: string;
  role: Role;
}

export interface AdminAccountPage {
  items: AdminAccount[];
  total: number;
  offset: number;
  limit: number;
}
