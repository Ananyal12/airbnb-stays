import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = { title: 'Airbnb | Holiday rentals, cabins, beach houses & more', description: 'Find a place to stay for your next trip.' };

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
