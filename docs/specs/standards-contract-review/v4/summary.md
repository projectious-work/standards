# Two gaps around the prototype are closed

## In short

You approved an approval page on which you can try a prototype. Two reviews of the finished code have since found two
gaps that a malicious prototype could use. The contract prescribes the faulty protection word for word, so it has to
be corrected first.

## What changes

| Topic | Before | After |
|---|---|---|
| Clipboard | A prototype could replace what you had copied, after one click | It cannot |
| Requests to the internet | In every browser a prototype could send what you had set to an address | Only in Safari, with a trick that is known |
| A column without a task, in the text with your choices | Not clear whether the word `nothing` stands there | It stands there |
| Numbers you can set | No limit stated | At most 15 decimal places, and not above about 9 quadrillion |
| Length of a text you can set | Not said how it is counted | An emoji may count as several characters |

## What it looks like

![A column without a task says nothing, as a word](design/choices.txt)

## What you decide

| Point | What it means |
|---|---|
| Better protection of the frame | One line and one rule for the browser are new. Everything else on the page stays as you approved it. |
| Accepted risk: a malicious prototype | In Firefox and Safari it could contact an address and so give away what you have set, but never the content of the page. You accepted this with version 3. New is only that Safari can also send a short message there. A second agent still reads each program first. |

## Terms and idea explained

A **prototype** is a small sample that behaves like the later product. It runs in a sealed frame inside the page.

The **clipboard** holds what you copied last. A program that replaces it can make you paste something you never saw,
for example a wrong account number.

An example of the second gap: you set 10 seconds on the page, and the prototype gets this value to show it. A malicious one
could have asked for a file whose address contains "10 seconds". The owner of that address would have learned it.

## Promises

| Promise | Kept by |
|---|---|
| A prototype cannot write to your clipboard by itself. | `STV-074` |
| A prototype never sees the content of the page. | `STV-074` |
| The text with your choices names every column, also an empty one. | `STV-078` |

## The contract in prose

Version 3 of this contract added four parts to the approval page that the reader operates. One of them is the prototype, a
small program in a sealed frame. The browser stops most of what such a program could do, but two ways were left open.

The first way led to the clipboard. The page takes away the function that writes to it before the program starts.
A picture with a special name misled this step, so that the function stayed. The new line finds the function in a way that no
name can mislead.

The second way led to the internet. The browser gets a list of the programs that may run in the frame, each with a
kind of fingerprint. The prototype could read this fingerprint and ask for a file with it from any address. The file was
never run, but the question had already gone out, and it could contain what the reader had set. Now the frame has a
second rule that allows no address at all.

Both ways were tried in Chromium, Firefox, and the engine of Safari, also from a frame inside the frame. With the old
protection the attacks worked in all three, with the new one they failed.

One gap is left. In Firefox and in the engine of Safari a program can announce an address, and the browser contacts it.
In the engine of Safari it can also make the browser send a short report. No way was found to prevent this. So a second agent
reads every program before a person sees the page, and the page says this beside the prototype.

Three places that were not clear are settled as well. An empty column in the order of work holds the word `nothing`. Numbers have
limits, because a browser cannot count exactly with every number. And the length of a text is counted the way browsers
count it, so that the check and the page agree.

Nothing else changes. Version 3 was in no release, so nobody has to do anything.
