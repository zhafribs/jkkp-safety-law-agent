# Sources

`sources/manifest.json` is the index. Each document entry has:

- `agency`: JKKP, CIDB, BOMBA, DOE, JTKSM, KPKT, PLANMalaysia, Penang State / PBT or MBPP / Penang PBT
- `class`: `law`, `code`, `guideline`, `circular` or `sop`
- `category`: the section of the agency website where it was found
- `status`: `in_force`, `repealed`, `revoked`, `not_yet_in_force` or `current`
- `url`: official document URL
- `source_pages`: official listing page(s) where the document was found
- `title`, `effective_date`, `note`, `sha256`, `bytes`, `file_type`
- `page_count`, `text_status`, `text_file`

`text_status` is `extracted` (text from the PDF), `ocr` (image-only PDF read with OCR), `binary` (ZIP/office file with no text snapshot) or `empty`.

Text files in `sources/text/` contain a small header followed by `===== PAGE N =====` markers. Cite the page marker number and the official URL. Repealed, revoked and not-yet-in-force documents are retained deliberately; check `status` before treating any document as current.
