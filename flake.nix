{
  description = "CS146S Dev Shell (nix-ld optimized)";
  inputs.nixpkgs.url = "github:nixos/nixpkgs/nixos-25.11";

  outputs = { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};
      # Define libraries specifically needed for Python binary wheels
      project-libs = with pkgs; [
        stdenv.cc.cc
        zlib
        libz
        openssl
        # Add libGL or others here if the assignment involves graphics/ML
      ];
    in {
      devShells.${system}.default = pkgs.mkShell {
        buildInputs = with pkgs; [
          micromamba
          poetry
          git
        ];

        shellHook = ''
          # 1. Mamba Setup
          export MAMBA_ROOT_PREFIX=$PWD/.mamba
          eval "$(micromamba shell hook -s zsh)"
          alias conda="micromamba"

          # 2. nix-ld Integration
          # This appends to your existing NIX_LD_LIBRARY_PATH if it exists
          export NIX_LD_LIBRARY_PATH="${pkgs.lib.makeLibraryPath project-libs}:''${NIX_LD_LIBRARY_PATH:-}"
          
          echo "--- CS146S (nix-ld mode) ---"
        '';
      };
    };
}
