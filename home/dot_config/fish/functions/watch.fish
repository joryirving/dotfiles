function watch --description 'watch with fish alias support'
    if test (count $argv) -gt 0
        if command -q viddy
            command viddy --disable_auto_save --differences --interval 2 --shell (status fish-path) $argv
        else if command -q watch
            command watch -x (status fish-path) -c "$argv"
        else
            echo "watch requires viddy or watch" >&2
            return 127
        end
    end
end
