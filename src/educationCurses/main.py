import curses

def main(stdscr):
    curses.curs_set(0)

    h, w = stdscr.getmaxyx()

    while True:
        stdscr.clear()
        stdscr.addstr(2, w // 2, "Enter 'q' to exit")
        stdscr.refresh()

        key = stdscr.getch()

        if key == ord('q'):
            break



curses.wrapper(main)
