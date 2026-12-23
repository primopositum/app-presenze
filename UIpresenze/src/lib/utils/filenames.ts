/**
 * Convenzione unica per i nomi dei file scaricati/generati dall'app.
 *
 * Formato: `<cognome>_<nome>_<ID>_<descrizione>.<estensione>`
 *
 * Vale per tutti i file PDF, ZIP e PNG. Deve restare allineata a
 * `AppPresenze/presenze/filenames.py` lato backend.
 */

/** Normalizza un frammento: accenti -> ASCII, spazi -> `_`, via i caratteri non sicuri. */
export function safeFilenamePart(value: unknown, fallback = ''): string {
  const raw = value === null || value === undefined ? '' : String(value);
  const ascii = raw
    .normalize('NFKD')
    .replace(/[̀-ͯ]/g, ''); // scarta i diacritici separati da NFKD
  const cleaned = ascii
    .trim()
    .replace(/\s+/g, '_')
    .replace(/[^A-Za-z0-9_.-]/g, '')
    .replace(/_{2,}/g, '_')
    .replace(/^_+|_+$/g, '');
  return cleaned || fallback;
}

export type UserNameParts = {
  nome?: string | null;
  cognome?: string | null;
  id?: number | string | null;
};

/** Compone `<cognome>_<nome>_<ID>_<descrizione>.<estensione>`. */
export function buildFilename(
  cognome: unknown,
  nome: unknown,
  id: unknown,
  descrizione: string,
  estensione: string
): string {
  const parts = [
    safeFilenamePart(cognome, 'cognome'),
    safeFilenamePart(nome, 'nome'),
    safeFilenamePart(id, '0'),
    safeFilenamePart(descrizione, 'file')
  ];
  const ext = safeFilenamePart(estensione, 'bin').replace(/^\.+/, '').toLowerCase();
  return `${parts.join('_')}.${ext}`;
}

/** Variante comoda a partire da un utente; `id` sovrascrivibile via `identifier`. */
export function buildUserFilename(
  user: UserNameParts | null | undefined,
  descrizione: string,
  estensione: string,
  identifier?: number | string | null
): string {
  return buildFilename(
    user?.cognome,
    user?.nome,
    identifier === undefined ? user?.id : identifier,
    descrizione,
    estensione
  );
}

/** Estrae il nome file da un header `Content-Disposition`, se presente. */
export function filenameFromContentDisposition(header: string | null): string | null {
  if (!header) return null;
  const utf8Match = header.match(/filename\*=UTF-8''([^;]+)/i);
  if (utf8Match?.[1]) return decodeURIComponent(utf8Match[1]);
  const filenameMatch = header.match(/filename="?([^";]+)"?/i);
  return filenameMatch?.[1] ?? null;
}
