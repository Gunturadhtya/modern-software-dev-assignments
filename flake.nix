{
  description = "CS146S Dev Shell (Architect Grade)";
  
  inputs.nixpkgs.url = "github:nixos/nixpkgs/nixos-25.11";

  outputs = { self, nixpkgs }:
    let
      system = "x86_64-linux";

      pkgs = import nixpkgs {
        inherit system;
        config.allowUnfree = true;
      };

      project-libs = with pkgs; [
        stdenv.cc.cc
        zlib
        libz
        openssl
        glibc
        icu
      ];
    in {
      devShells.${system}.default = pkgs.mkShell {
        nativeBuildInputs = with pkgs; [
          micromamba
          poetry
          git
          claude-code
          claude-code-router
          gh
        ];

        shellHook = ''
          # 1. nix-ld Integration
          # Use lib.makeLibraryPath for maintainability
          export NIX_LD_LIBRARY_PATH="${pkgs.lib.makeLibraryPath project-libs}:''${NIX_LD_LIBRARY_PATH:-}"
          
          # 2. Mamba/Poetry Shell Safety
          # Ensure local python tools don't pollute the Nix store paths
          export PYTHONNOUSERSITE=1
          
          echo "--- CS146S (Architect Mode: Stable Dependencies) ---"
        '';
      };
    };
}
