/* Functions without a bound (LNG-C-015). Include this header last: the compiler then refuses them.
 */
#ifndef APP_BANNED_H
#define APP_BANNED_H

#undef strcpy /* on macOS, <string.h> and <stdio.h> define these four as macros */
#undef strcat
#undef sprintf
#undef vsprintf
#pragma GCC poison gets strcpy strcat sprintf vsprintf strtok atoi atol

#endif
