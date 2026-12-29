/* Functions without a bound (LNG-C-015). Include this header last: the compiler then refuses them.
 */
#ifndef APP_BANNED_H
#define APP_BANNED_H

#pragma GCC poison gets strcpy strcat sprintf vsprintf strtok atoi atol

#endif
