import { Component, type ReactNode } from "react";
import { PageTitle } from "./ui";

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
}

export class ErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(): State {
    return { hasError: true };
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo): void {
    console.error("ErrorBoundary caught:", error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen flex flex-col items-center justify-center p-6 page-theme page-container">
          <PageTitle className="text-xl font-semibold mb-2">Что-то пошло не так</PageTitle>
          <p className="text-center text-hint mb-6">
            Попробуйте обновить страницу или вернуться позже.
          </p>
          <button
            type="button"
            onClick={() => window.location.reload()}
            className="btn-base btn-accent px-6 py-3 rounded-xl"
          >
            Обновить
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}
